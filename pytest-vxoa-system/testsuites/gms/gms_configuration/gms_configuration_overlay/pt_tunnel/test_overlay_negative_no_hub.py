import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_negative_no_hub
]
class TestOverlayNegativeNoHub(unittest.TestCase):
    """
    GMS-12287:Verify traffic flow when we no hub selected for the overlay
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

    def test_overlay_negative_no_hub(self):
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
        
        ol = 'GMS_12287'
        self.step.genStep('Open BIO page.')
        biot = BusinessIntentOverlaysTab()
        menu = Menu()
        menu.open(biot.menu_nav[0], biot.menu_nav[1])
        
        self.step.genStep('Add a new overlay.')
        biot.be.link(ui_name=biot.el['link def_add_name']).click()
        biot.be.inputbox(ui_name=biot.el['inputbox overlay_name'], section=biot.el['text text_create_overlay']).set(ol)
        biot.be.button(ui_name=biot.el['button add'], section=biot.el['text text_create_overlay']).click()
        biot.waitWaitingDialogInvisiable()
        biot.waitWaitingDialogInvisiable()
        
        self.step.genStep('Set "Match Traffic".')
        time.sleep(5)
        biot.be.select(ui_name=biot.el['select def_match_traffic']).set(self.drive_data['match_traffic'][1])
        biot.be.inputbox(ui_name=biot.el['inputbox def_match_traffic']).set(self.lan_labels[1])
        
        self.step.genStep('Set "Topology" to hub & spoke but not choose appliance as hub.')
        biot.be.text(ui_name=biot.el['text def_hub'], section=biot.el['text def_topology']).click()
        
        self.step.genStep("Select one value for the 'Primary'")
        biot.be.checkbox(ui_name=self.wan_labels[0], section=biot.el['text def_primary']).set(True)
        
        self.step.genStep("Click the 'save all' button")
        biot.be.button(ui_name=biot.el['button def_save'], section=biot.el['text def_title']).click()
        
        self.step.genStep('Verify message "{}" is given.'.format(biot.el['text alarm_msg_no_hub']))
        assert_true(biot.be.text(ui_name=biot.el['text alarm_msg_no_hub']).is_displayed())
        
        self.step.genStep('Save it all the same.')
        biot.be.button(ui_name=biot.el['button save_overlays']).click()
        biot.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify message of saving successfully is given.')
        assert_true(biot.be.text(ui_name=biot.el['text message_save']).is_displayed())
        
        self.step.genStep('Apply this overlay to appliances.')
        ol_cfgs = self.gmsrest.getOverlays()
        for cfg in ol_cfgs:
            if cfg['name'] == ol:
                ol_id = cfg['id']
        self.gmsrest.addApplyOverlays(overlayid=ol_id)
        
        self.step.genStep("Verify no overlay/Underlay tunnels is created and passh through tunnel is created.")
        time.sleep(30)
        menu = Menu()
        tun_tab = TunnelsTab()
        menu.open(tun_tab.menu_nav[0], tun_tab.menu_nav[1])
        time.sleep(10)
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
        
        
