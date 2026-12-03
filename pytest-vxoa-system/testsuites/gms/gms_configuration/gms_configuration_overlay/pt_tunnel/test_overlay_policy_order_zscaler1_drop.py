import lab_credentials
import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_policy_order_zscaler1_drop
]
class TestOverlayPolicyOrderZscaler1Drop(unittest.TestCase):
    """
    Add policy "send to zscaler1 " and configure to two  passthrough tunnels with peer-name zscaler1 with policy order send to zscaler 1 ,  drop
    traffic matching the overlay should be send to zscaler1 and load balance between two pass through tunnels 
    bring down one of the tunnels and traffic should flow through second Zscaler tunnel
    if both tunnels are down traffic should be dropped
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

    def test_overlay_policy_order_zscaler1_drop(self):
        self.step.genStep("Set wan0 interfaces of two appliance to MPLS and LAN0 to Data.")
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.drive_data['lan_label']
        self.wan_labels = self.drive_data['wan_label']
        cur_setting = applianceGet(RestURL.DEPLOYMENT)
        if cur_setting['sysConfig']['mode'] == 'bridge':
            src_ip = cur_setting['modeIfs'][0]["applianceIPs"][0]['ip']
        elif cur_setting['sysConfig']['mode'] == 'router':
            src_ip = cur_setting['modeIfs'][2]["applianceIPs"][0]['ip']
        self.org_setting = copy.deepcopy(cur_setting)
        cur_setting = self.gmsrest.changeInterfaceLabel(cur_setting, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting['sysConfig'], 'modeIfs':cur_setting['modeIfs'], 'dpRoutes':cur_setting['dpRoutes']})
        cur_setting_b = applianceGet(RestURL.DEPLOYMENT, other_app = 'yes')
        self.org_setting_b = copy.deepcopy(cur_setting_b)
        cur_setting_b = self.gmsrest.changeInterfaceLabel(cur_setting_b, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting_b['sysConfig'], 'modeIfs':cur_setting_b['modeIfs'], 'dpRoutes':cur_setting_b['dpRoutes']}, other_app = 'yes')
        
        self.step.genStep("Enable appliances local subnets.")
        list(map(lambda x: configLocalSubnetsSharing(x), self.spsessions))
        
        ol = 'olpt'
        self.step.genStep("Add a new overlay {0}:\n\
                            Match Traffic: {1}\n\
                            Wan ports: {2}\n\
                            Internet Traffic: Send_service_1-->Drop"
                            .format(ol, self.lan_labels[1], self.wan_labels[0]))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[0]]],"backup": []},
                "internetPolicy":{"policyList":["service_1"], "localBreakout":{"primary":[],"backup":[]}}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        
        self.step.genStep("Set the internal subnets.")
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {"subnets":[(lab_credentials.get('ip_0012') + "/24")]})
        
        self.step.genStep("Create a service zscaler1.")
        sv_name = 'zscaler1'
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {"service_1": {"name": sv_name}})
        
        self.step.genStep("Apply the overlay.")
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep('Add two pass through tunnel with service "{}".'.format(sv_name))
        pt_tun_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        org_pt = copy.deepcopy(pt_tun_cfg)
        self.pt_name1 = pt_name1 = 'zs_tun1'
        self.pt_name2 = pt_name2 = 'zs_tun2'
        pt_tun_cfg.update({pt_name1:{"alias":pt_name1,"admin":"up","mode":"no_encap","nat_mode":"none","presharedkey":"","source":src_ip,"destination":("0.0.0.0"),"max_bw_auto":True,"peername":sv_name,"self":pt_name1,"max_bw":0,"ipsec_enable":False}})
        pt_tun_cfg.update({pt_name2:{"alias":pt_name2,"admin":"up","mode":"no_encap","nat_mode":"none","presharedkey":"","source":src_ip,"destination":("0.0.0.0"),"max_bw_auto":True,"peername":sv_name,"self":pt_name2,"max_bw":0,"ipsec_enable":False}})
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, pt_tun_cfg)
        
        ###traffic matching the overlay should be send to zscaler1 and load balance between two pass through tunnels 
        self.step.genStep("Generate flows from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify load balance is up in the two pass through tunnels with the four flows.")
        mft = FlowsTab()
        menu = Menu()
        time.sleep(15)
        menu.open(mft.menu_nav[0],mft.menu_nav[1])
        time.sleep(5)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        ob_tns = []
        appa_name = applianceGet(RestURL.HOSTNAME)
        for dt in tb_dt:
            if dt[0] == appa_name['hostname']:
                if dt[1] == 'Icmp':
                    ob_tns.append(dt[11][:dt[11].index(' (nexthop')])
        self.step.genInfo('Outbound tunnels: "{}".'.format(ob_tns))
        for pt_name in [pt_name1, pt_name2]:
            assert_true(pt_name in ob_tns)
        
        self.step.genStep('Stop the flow.')
        pingAbort(self.tgs[0])
        
        ###traffic matching the overlay should be send to zscaler1 and load balance between two pass through tunnels.
        self.step.genStep('Down "{}" tunnel one.'.format(sv_name))
        cur_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        for cfg in cur_cfg:
            if cur_cfg[cfg]['alias'] == pt_name1:
                cur_cfg[cfg]['admin'] = 'down'
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, cur_cfg)
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify flows are passthrough from tunnel two.")
        time.sleep(10)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        ob_tns = []
        for dt in tb_dt:
            if dt[0] == appa_name['hostname']:
                if dt[1] == 'Icmp':
                    ob_tns.append(dt[11][:dt[11].index(' (nexthop')])
        for ob_tn in ob_tns:
            assert_equal(pt_name2, ob_tn)
        
        self.step.genStep('Stop the flow.')
        pingAbort(self.tgs[0])
        
        ###if both tunnels are down traffic should be dropped
        self.step.genStep('Down "{}" tunnel two.'.format(sv_name))
        cur_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        for cfg in cur_cfg:
            if cur_cfg[cfg]['alias'] == pt_name2:
                cur_cfg[cfg]['admin'] = 'down'
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, cur_cfg)
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify this flow is dropped.")
        time.sleep(10)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[0] == appa_name['hostname']:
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
            postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting['sysConfig'], 'modeIfs':self.org_setting['modeIfs'], 'dpRoutes':self.org_setting['dpRoutes']})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting_b['sysConfig'], 'modeIfs':self.org_setting_b['modeIfs'], 'dpRoutes':self.org_setting_b['dpRoutes']}, other_app = 'yes')
            appliancePost(RestURL.THIRD_PARTY_TUNNELS_DELETE, [self.pt_name1, self.pt_name2])
            Sel().quit()
        
        
