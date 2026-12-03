import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_overlay_apply
]
class TestConfigurationWizardOverlayApply(unittest.TestCase):
    """
    sel-1296:Verify user can apply overlay configurations
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ConfigurationWizard()
        self.page = BusinessIntentOverlaysTab()
        self.gmsrest = GmsRest()
        
    def test_ConfigurationWizardOverlayApply(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.overlay_name = genRandomChar("alphabet", 8)
        def_data = {'name': "%s" % self.overlay_name, 
                    'topology': {'topologyType': 1, 'hubs': []}, # topologyType: Mesh:1 ; Hub and Spoke:2
                    'match': {'interfaceLabel': '4'}, # interfaceLabel - label id; acl - acl name
                    'brownoutThresholds': {'loss': 0, 'latency': 0, 'jitter': 0},
                    'wanPorts': {'primary': ['2'], 'backup': []}, # label id
                    'useBackupOnBrownout': False, # Blackout:False ; Brownout:True
                    'crossConnect': False,
                    'bondingPolicy': 1, # High availability:1 ; High quality:2 ; High throughput:3 ; High efficiency:4
                    'overlayFallbackOption': 3, # Pass Through:1 ; Pass Through Unshaped:2 ; Drop:3
                    'trafficClass': '1',
                    'boostTraffic': False
                    }
                    
        self.gmsrest.addOverlay(def_data)
        
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)

        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_overlay['icon whole_page'],ignore_hidden=True).xpath     
     
        for i in range(3):
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
        time.sleep(5)

        assert_true(self.overlay_name in self.report.be.icon(attr=self.report.el_overlay["icon overlay"],ignore_hidden=True).text)
        self.report.be.checkbox(ui_name="%s" % self.overlay_name,section=get_section).set(True)
        self.report.be.link(ui_name=self.report.el_overlay['link apply'],section=get_section).click(1)
        time.sleep(5)
        self.report.be.icon(attr=self.report.el_overlay['icon close'],section=get_section).click(1)

        self.step.genStep("get the rest api data from appliance")
        app_result= applianceGet(RestURL.OVERLAYS_CONFIG, other_app = 'no')[0]["name"]
        pri_result = applianceGet(RestURL.OVERLAYS_CONFIG, other_app = 'no')[0]['wanPorts']['primary']
        assert_equal(self.overlay_name, app_result)
        assert_equal(def_data['wanPorts']['primary'],pri_result)
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()   
        
    
