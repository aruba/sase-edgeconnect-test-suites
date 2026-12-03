import lab_credentials
import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_policy_order_bol_drop
]
class TestOverlayPolicyOrderBolDrop(unittest.TestCase):
    """
    GMS-12313:Enable one of the wan link as the primary and other as backup , > internet traffic should flow through primary link
    GMS-12315:If primary link goes down , backup should be the new primary and > internet traffic should flow through secondary link
    GMS-12320:If both wan links are selected as primary load balancing should be done between the links
    GMS-12336:If both wan links are down > internet traffic should be dropped
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def test_overlay_policy_order_bol_drop(self):
        self.step.genStep("Set wan0 interfaces of two appliance to MPLS and lan0 to Data.")
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.drive_data['lan_label']
        self.wan_labels = self.drive_data['wan_label']
        cur_setting = applianceGet(RestURL.DEPLOYMENT)
        self.org_setting = copy.deepcopy(cur_setting)
        cur_setting = self.gmsrest.changeInterfaceLabel(cur_setting, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0], 'lan1':self.lan_labels[0], 'wan1': self.wan_labels[1]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting['sysConfig'], 'modeIfs':cur_setting['modeIfs'], 'dpRoutes':cur_setting['dpRoutes']})
        cur_setting_b = applianceGet(RestURL.DEPLOYMENT, other_app = 'yes')
        self.org_setting_b = copy.deepcopy(cur_setting_b)
        cur_setting_b = self.gmsrest.changeInterfaceLabel(cur_setting_b, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0], 'lan1':self.lan_labels[0], 'wan1': self.wan_labels[1]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting_b['sysConfig'], 'modeIfs':cur_setting_b['modeIfs'], 'dpRoutes':cur_setting_b['dpRoutes']}, other_app = 'yes')
        
        self.step.genStep("Enable appliances local subnets.")
        list(map(lambda x: configLocalSubnetsSharing(x), self.spsessions))
        
        ol = 'pt-ol-12313'
        self.step.genStep("Add a new overlay {3}:\nMatch Traffic: {0}\nWan ports: {1}\nInternet Traffic: Break Out Locally(primay {1}, backup {2})-->Drop.".format(self.lan_labels[1], self.wan_labels[0], self.wan_labels[1], ol))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[0]]],"backup": []},
                "internetPolicy":{"policyList":["local_breakout"],"localBreakout":{"primary":[wan_labels[self.wan_labels[0]]],"backup":[wan_labels[self.wan_labels[1]]]}}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        
        self.step.genStep("Set the internal subnets.")
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {"subnets":[(lab_credentials.get('ip_0012') + "/24")]})
        
        self.step.genStep("Apply the overlay.")
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep('Verify passthrough tunnels for policy "Break Out Locally is created.')
        menu = Menu()
        tun_tab = TunnelsTab()
        menu.open(tun_tab.menu_nav[0], tun_tab.menu_nav[1])
        time.sleep(10)
        tun_tab.be.button(ui_name=tun_tab.el['button def_passthrough']).click()
        tb_dt = tun_tab.tb.data()
        pt_tun_name_p = 'Passthrough_' + self.wan_labels[0] + '_' + ol
        ps_name_p = 'Overlay_' + ol + '_Primary'
        pt_tun_name_b = 'Passthrough_' + self.wan_labels[1] + '_' + ol
        ps_name_b = 'Overlay_' + ol + '_Backup'
        for dt in tb_dt:
            if dt[2] == pt_tun_name_p:
                assert_equal(ps_name_p, dt[9])
            if dt[2] == pt_tun_name_b:
                assert_equal(ps_name_b, dt[9])
        
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ["9090"], protocol='tcp')
        
        self.step.genStep("Verify this flow is passthrough from the primary tunnel.")
        mft = FlowsTab()
        menu.open(mft.menu_nav[0],mft.menu_nav[1])
        time.sleep(8)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[7] == '9090':
                assert_true(pt_tun_name_p in dt[11])
                assert_true(pt_tun_name_p in dt[12])
        
        self.step.genStep('Stop the flow.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
               
        ###GMS-12315:If primary link goes down , backup should be the new primary and > internet traffic should flow through secondary link
        self.step.genStep('Down the primary passthrough tunnel.')
        cur_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        for cfg in cur_cfg:
            if cur_cfg[cfg]['alias'] == pt_tun_name_p:
                cur_cfg[cfg]['admin'] = 'down'
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, cur_cfg)
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify this flow is passthrough from the backup tunnel.")
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[1] == 'Icmp':
                assert_true(pt_tun_name_b in dt[11])
        
        self.step.genStep('Stop the flow.')
        pingAbort(self.tgs[0])
        
        ###GMS-12320:If both wan links are selected as primary load balancing should be done between the links
        self.step.genStep('Set all the two passthrough tunnels as primary.')
        data['internetPolicy'] = {"policyList":["local_breakout"],"localBreakout":{"primary":[wan_labels[self.wan_labels[0]], wan_labels[self.wan_labels[1]]],"backup":[]}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify load balance is up in the two pass through tunnels with the four flows.")
        time.sleep(2)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        ob_tns = []
        appa_name = applianceGet(RestURL.HOSTNAME)
        for dt in tb_dt:
            if dt[0] == appa_name['hostname']:
                if dt[1] == 'Icmp':
                    ob_tns.append(dt[11][:dt[11].index(' (nexthop')])
        pt_tun_name_0 = 'Passthrough_' + self.wan_labels[0] + '_' + ol
        pt_tun_name_1 = 'Passthrough_' + self.wan_labels[1] + '_' + ol
        self.step.genInfo('Outbound tunnels: "{}".'.format(ob_tns))
        for pt_name in [pt_tun_name_1, pt_tun_name_0]:
            assert_true(pt_name in ob_tns)
        
        self.step.genStep('Stop the flow.')
        pingAbort(self.tgs[0])
        
        ###GMS-12336:If both wan links are down > internet traffic should be dropped
        self.step.genStep('Down the two primary passthrough tunnels.')
        cur_cfg_1 = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        cur_cfg_2 = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG, 'yes')
        for cur_cfg in [cur_cfg_1, cur_cfg_2]:
            for cfg in cur_cfg:
                cur_cfg[cfg]['admin'] = 'down'
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, cur_cfg_1)
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, cur_cfg_2, 'yes')
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify the flow is dropped.")
        time.sleep(2)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[1] == 'Icmp':
                assert_equal(dt[11], 'Policy drop')
        
        self.step.genStep('Stop the flow.')
        pingAbort(self.tgs[0])
        
    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("Restore every setting about overlay.")
            list(map(lambda x: configLocalSubnetsSharing(x, 'disable'), self.spsessions))
            self.gmsrest.removeApplyOverlay()
            time.sleep(10)
            self.gmsrest.delOverlays()
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {"subnets":[]})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting['sysConfig'], 'modeIfs':self.org_setting['modeIfs'], 'dpRoutes':self.org_setting['dpRoutes']})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting_b['sysConfig'], 'modeIfs':self.org_setting_b['modeIfs'], 'dpRoutes':self.org_setting_b['dpRoutes']}, other_app = 'yes')
            Sel().quit()
        
        
