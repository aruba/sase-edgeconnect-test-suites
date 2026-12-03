import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_summary
]
class TestConfigurationWizardSummary(unittest.TestCase):
    """
    sel-1297:Verify the summary page status when all the steps are applied successfully
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ConfigurationWizard()
        
    def test_ConfigurationWizardSummary(self):
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_close['icon whole_page'],ignore_hidden=True).xpath     
     
        for i in range(3):
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
        time.sleep(5)

        self.report.be.link(ui_name=self.report.el_overlay['link apply'],section=get_section).click(1)
        time.sleep(5)
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el_close,['text def_','button close','button go_back']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=get_section).is_displayed())
             
        assert_equal("Done",self.report.be.icon(attr=self.report.el_close['icon finish'],ignore_hidden=True).text)
        assert_true("Success" in self.report.be.icon(attr=self.report.el_close['icon add_app'],ignore_hidden=True).text)
        assert_true("Success" in self.report.be.icon(attr=self.report.el_close['icon add_loc'],ignore_hidden=True).text)
       #assert_true("Success" in self.report.be.icon(attr=self.report.el_close['icon add_temp'],ignore_hidden=True).text)
        assert_true("Success" in self.report.be.icon(attr=self.report.el_close['icon add_subnet'],ignore_hidden=True).text)
        
        self.report.be.icon(attr=self.report.el_close['icon close'],section=get_section).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()   
        
