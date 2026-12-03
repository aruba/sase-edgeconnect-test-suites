import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.passthrough_tunnels,
    pytest.mark.test_overlay_negative_multi_interface_same_label
]
class TestOverlayNegativeMultiInterfaceSameLabel(unittest.TestCase):
    """
    GMS-12250:Verify overlay and underlay tunnels will not be created when multiple interfaces uses same wan label.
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

    def test_overlay_negative_multi_interface_same_label(self):
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.drive_data['lan_label']
        self.wan_labels = self.drive_data['wan_label']
        cur_setting = applianceGet(RestURL.DEPLOYMENT)
        self.org_setting = copy.deepcopy(cur_setting)
        self.step.genStep("Set label of interfaces wan0 and wan1 all to {}".format(self.wan_labels[0]))
        cur_setting = self.gmsrest.changeInterfaceLabel(cur_setting, {'wan1':self.wan_labels[0], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting['sysConfig'], 'modeIfs':cur_setting['modeIfs'], 'dpRoutes':cur_setting['dpRoutes']})
        cur_setting_b = applianceGet(RestURL.DEPLOYMENT, other_app = 'yes')
        self.org_setting_b = copy.deepcopy(cur_setting_b)
        cur_setting_b = self.gmsrest.changeInterfaceLabel(cur_setting_b, {'lan0':self.lan_labels[1], 'wan0': self.wan_labels[0]})
        appliancePost(RestURL.DEPLOYMENT, {'sysConfig':cur_setting_b['sysConfig'], 'modeIfs':cur_setting_b['modeIfs'], 'dpRoutes':cur_setting_b['dpRoutes']}, other_app = 'yes')
        
        self.step.genStep('Verify alarm for duplicate wan label is generated.')
        alarm_msg = self.drive_data['alarm_msg'][0].format(self.wan_labels[0])
        alarms = self.gmsrest.getApplianceAlarmById('0.NE')
        have_alarm = False
        for alm in alarms:
            if alarm_msg == alm['description']:
                have_alarm = True
        assert_true(have_alarm, 'Alarm for duplicate wan label is not generated.')
        
        self.step.genStep("Enable appliances local subnets.")
        list(map(lambda x: configLocalSubnetsSharing(x), self.spsessions))
        
        ol = 'pt-ol-12382'
        self.step.genStep("Add a new overlay {0}:\nMatch Traffic: {1}\nWan ports: {2}\nInternet Traffic: Drop.".format(ol, self.lan_labels[1], self.wan_labels[0]))
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.lan_labels[1]]},
                "wanPorts": {"primary": [wan_labels[self.wan_labels[0]]],"backup": []},
                "internetPolicy":{"policyList":[]}
                }
        self.ol_id = self.gmsrest.addOverlay(data)     
        
        self.step.genStep("Apply the overlay.")
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        time.sleep(120)
        
        self.step.genStep('Verify overlay tunnels for this apply is not created.')
        menu = Menu()
        tun_tab = TunnelsTab()
        menu.open(tun_tab.menu_nav[0], tun_tab.menu_nav[1])
        time.sleep(5)
        tun_tab.be.button(ui_name=tun_tab.el['button def_refresh']).click(3)
        tun_tab.be.button(ui_name=tun_tab.el['button overlay']).click(10)
        tb_dt = tun_tab.tb.data()
        assert_equal(tb_dt, [])
        
        self.step.genStep('Verify underlay tunnels for this apply is not created.')
        tun_tab.be.button(ui_name=tun_tab.el['button underlay']).click(3)
        test_app_name1 = self.sps[1]['name'].upper()
        test_app_name0 = self.sps[0]['name'].upper()
        underlay_name1 = 'to_' + test_app_name1 + '_' + self.wan_labels[0] + '-' + self.wan_labels[0]
        underlay_name0 = 'to_' + test_app_name0 + '_' + self.wan_labels[0] + '-' + self.wan_labels[0]
        tb_dt = tun_tab.tb.data()
        for tn in tb_dt:
            assert_true(tn[2] != underlay_name1 and tn[2] != underlay_name0)
        
    def tearDown(self):
        try:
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
        
        
