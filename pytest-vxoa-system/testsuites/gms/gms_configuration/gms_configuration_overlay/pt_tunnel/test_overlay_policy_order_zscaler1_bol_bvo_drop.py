import lab_credentials
import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_policy_order_zscaler1_bol_bvo_drop
]
class TestOverlayPolicyOrderZscaler1BolBvoDrop(unittest.TestCase):
    """
    GMS-12359:traffic matching the overlay should be sent to zscaler1
    GMS-12360:bring down one of the tunnels and traffic should flow through second Zscaler tunnel
    GMS-12361:if both tunnels are down traffic should break out locally => send through the primary tunnel
    GMS-12369:if primary and backup tunnels are down traffic should backhaul to overlay > traffic should flow through underlay tunnels , ( advertise 0.0.0.0/0 through remote peer )
    GMS-12370:if subnet not found => send traffic through peer unavailable action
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

    def test_overlay_policy_order_zscaler1_bol_bvo_drop(self):
        self.step.genStep("Set wan0 interfaces of two appliance to MPLS and lan0 to Data.")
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
                            Internet Traffic: Send_service_1-->Break Out Locally(primay {2}, backup '')-->Backhaul Via Overlay-->Drop\n\
                            Peer Unavailable Action:Pass through {2}."
                            .format(ol, self.lan_labels[1], self.wan_labels[0]))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[0]]],"backup": []},
                "internetPolicy":{"policyList":["service_1","local_breakout","backhaul_via_overlay"], "localBreakout":{"primary":[wan_labels[self.wan_labels[0]]],"backup":[]}},
                "overlayFallbackOption":'label_'+wan_labels[self.wan_labels[0]]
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
        self.pt_name1 = pt_name1 = 'zs_tun1'
        self.pt_name2 = pt_name2 = 'zs_tun2'
        pt_tun_cfg.update({pt_name1:{"alias":pt_name1,"admin":"up","mode":"no_encap","nat_mode":"none","presharedkey":"","source":src_ip,"destination":("0.0.0.0"),"max_bw_auto":True,"peername":sv_name,"self":pt_name1,"max_bw":0,"ipsec_enable":False}})
        pt_tun_cfg.update({pt_name2:{"alias":pt_name2,"admin":"up","mode":"no_encap","nat_mode":"none","presharedkey":"","source":src_ip,"destination":("0.0.0.0"),"max_bw_auto":True,"peername":sv_name,"self":pt_name2,"max_bw":0,"ipsec_enable":False}})
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, pt_tun_cfg)
        
        ### traffic matching the overlay should be sent to zscaler1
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
        time.sleep(15)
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
        
        ###bring down one of the tunnels and traffic should flow through second Zscaler tunnel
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
        
        self.step.genStep("Verify flows are passthrough from second tunnel.")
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
        
        ###if both tunnels are down traffic should break out locally => send through the primary tunnel
        self.step.genStep('Down "{}" tunnel two.'.format(sv_name))
        cur_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        for cfg in cur_cfg:
            if cur_cfg[cfg]['alias'] == pt_name2:
                cur_cfg[cfg]['admin'] = 'down'
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, cur_cfg)
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify traffic should break out locally via primary tunnel.")
        time.sleep(10)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        pt_tun_name_p = 'Passthrough_' + self.wan_labels[0] + '_' + ol
        for dt in tb_dt:
            if dt[1] == 'Icmp':
                assert_true(pt_tun_name_p in dt[11])
                assert_true(pt_tun_name_p in dt[12])
        
        self.step.genStep('Stop the flow.')
        pingAbort(self.tgs[0])
        
        ###if primary and backup tunnels are down traffic should backhaul to overlay > traffic should flow through underlay tunnels.
        self.step.genStep('Disable the primary tunnel.')
        cur_cfg = applianceGet(RestURL.THIRD_PARTY_TUNNELS_CONFIG)
        for cfg in cur_cfg:
            if cur_cfg[cfg]['alias'] == pt_tun_name_p:
                cur_cfg[cfg]['admin'] = 'down'
        appliancePost(RestURL.THIRD_PARTY_TUNNELS_CONFIG, cur_cfg)
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify traffic should flow through underlay tunnels.")
        time.sleep(10)
        other_host = applianceGet(RestURL.HOSTNAME, 'yes')['hostname']
        to_b_ly = 'to_' + other_host + '_' + ol
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[0] == appa_name['hostname']:
                if dt[1] == 'Icmp':
                    assert_equal(to_b_ly,  dt[11])
        
        self.step.genStep('Stop the flow.')
        pingAbort(self.tgs[0])
        
        ###if subnet not found => send traffic through peer unavailable action.
        self.step.genStep("Disable appliances local subnets shareing.")
        list(map(lambda x: configLocalSubnetsSharing(x, 'disable'), self.spsessions))
        
        self.step.genStep("Generate a flow from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify traffic is dropped.")
        time.sleep(10)
        mft.be.button(ui_name=mft.el['button def_refresh']).click(8)
        tb_dt = mft.tb.data()
        for dt in tb_dt:
            if dt[1] == 'Icmp':
                assert_true(dt[11], 'Policy drop')
        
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
        
        
