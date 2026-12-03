import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_negative_apply_one_app
]
class TestOverlayNegativeApplyOneApp(unittest.TestCase):
    """
    GMS-12265:verify traffic flow when no peer is slelected for the overlay  ; apply overlay for only one appliance no peer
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

    def test_overlay_negative_apply_one_app(self):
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
        
        ol = 'GMS-12265'
        self.step.genStep("Add a new overlay {0}:\nMatch Traffic: {1}\nWan ports: {2}\nInternet Traffic: Backhual Via Overlay-->Drop.".format(ol, self.lan_labels[1], self.wan_labels[0]))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[0]]],"backup": []},
                "internetPolicy":{"policyList":["backhaul_via_overlay"], "localBreakout":{"primary":[],"backup":[]}}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        
        self.step.genStep("Apply the overlay.")
        self.gmsrest.addApplyOverlays(nepk='0.NE', overlayid=self.ol_id)
        
        self.step.genStep("Verify no overlay/Underlay tunnels is created and passh through tunnel is created.")
        time.sleep(30)
        menu = Menu()
        tun_tab = TunnelsTab()
        menu.open(tun_tab.menu_nav[0], tun_tab.menu_nav[1])
        time.sleep(10)
        tun_tab.be.button(ui_name=tun_tab.el['button def_refresh']).click(8)
        tun_tab.be.button(ui_name=tun_tab.el['button overlay']).click(1.5)
        assert_equal(tun_tab.tb.data(), [])
        tun_tab.be.button(ui_name=tun_tab.el['button underlay']).click(1.5)
        pt_tunnels = tun_tab.tb.data()
        for pt_tn in pt_tunnels:
            assert_true(pt_tn[2] == tun_tab.el['text no_data_message'] or 'to_' not in pt_tn[2])
        tun_tab.be.button(ui_name=tun_tab.el['button def_passthrough']).click(1.5)
        pt_tunnels = tun_tab.tb.data(columns=[tun_tab.el['table pt_pt_tunnel']])
        pt_tun_name_p = 'Passthrough_' + self.wan_labels[0] + '_' + ol
        assert_true([pt_tun_name_p] in pt_tunnels)
        
        self.step.genStep("Generate flows from tga to tgb.")
        time.sleep(30)
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep("Verify traffic flow go through pass-through tunnel.")
        mft = FlowsTab()
        menu = Menu()
        time.sleep(15)
        menu.open(mft.menu_nav[0],mft.menu_nav[1])
        time.sleep(15)
        tb_dt = mft.tb.data()
        appa_name = applianceGet(RestURL.HOSTNAME)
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
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting['sysConfig'], 'modeIfs':self.org_setting['modeIfs'], 'dpRoutes':self.org_setting['dpRoutes']})
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_setting_b['sysConfig'], 'modeIfs':self.org_setting_b['modeIfs'], 'dpRoutes':self.org_setting_b['dpRoutes']}, other_app = 'yes')
            Sel().quit()
        
        
