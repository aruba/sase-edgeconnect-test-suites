import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_overlay_add
]
class TestConfigurationWizardOverlayAdd(unittest.TestCase):
    """
    sel-1293:Add Overlays and verify it is displayed correctly in the step
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.report = ConfigurationWizard()
        self.page = BusinessIntentOverlaysTab()
        self.gmsrest = GmsRest()
        
    def test_ConfigurationWizardOverlayAdd(self):
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        time.sleep(10)
        self.step.genStep("Add a new overlay name.")
        self.page.be.link(ui_name=self.page.el['link def_add_name'], section=self.page.el['section over_section']).click()
        overlay_name = genRandomChar(str_type = "alphabet",length=6)
        self.page.be.inputbox(ui_name=self.page.el['inputbox overlay_name'], section=self.page.el['text text_create_overlay']).set(overlay_name)
        self.page.be.button(ui_name=self.page.el['button add_overlay_name'], section=self.page.el['text text_create_overlay']).click()
        time.sleep(3)
        
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)

        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_overlay['icon whole_page'],ignore_hidden=True).xpath     
     
        for i in range(3):
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)

        assert_true(overlay_name in self.report.be.icon(attr=self.report.el_overlay["icon overlay"],ignore_hidden=True).text)
        self.report.be.icon(attr=self.report.el_overlay['icon close'],section=get_section).click(1)

    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
    
        
