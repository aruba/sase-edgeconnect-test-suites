import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_basic_default_view
]
class TestConfigurationWizardBasicDefaultView(unittest.TestCase):
    """
    Verify the default view of configuration wizard basic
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

    def test_ConfigurationWizardBasicDefaultView(self):
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)

        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        
        get_els = self.report.be.el['gms_configuration_wizard_step_1']
        get_section = self.report.be.icon(attr=get_els['icon whole_page'],ignore_hidden=True).xpath        
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(get_els,['inputbox def_','text def_','radiobutton def_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=get_section).is_displayed())
        assert_true(self.report.be.icon(attr=get_els['icon close'],section=get_section).is_displayed())
            
        self.step.genStep("verify the link is displayed and disabled or enabled")    
        prev = self.report.be.link(ui_name = get_els['link previous'], section = get_section)
        next = self.report.be.link(ui_name = get_els['link next'], section = get_section)
        apply = self.report.be.link(ui_name = get_els['link apply'], section = get_section)
        assert_true('Disabled' in prev.attr_class)
        assert_false('Disabled' in next.attr_class)
        assert_true('Disabled' in apply.attr_class)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
