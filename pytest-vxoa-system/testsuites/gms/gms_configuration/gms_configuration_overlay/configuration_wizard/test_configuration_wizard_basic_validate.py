import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_basic_validate
]
class TestConfigurationWizardBasicValidate(unittest.TestCase):
    """
    Verify that current configuration wizard validation 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ConfigurationWizard()
    
    def test_ConfigurationWizardBasicBasicValidate(self):
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        
        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        
        self.step.genStep("send invalid data into inputbox 'hostname'")
        get_section = self.report.be.icon(attr=self.report.el_appliance['icon whole_page'],ignore_hidden=True).xpath   
        self.name = genRandomChar(str_type = "spec_char",length=8)
        org_host = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_hostname'],section=get_section,ignore_hidden=True).value
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_hostname'],section=get_section,ignore_hidden=True).set(self.name)
        self.report.be.link(ui_name=self.report.el_appliance['link next'],section=get_section).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el_appliance["text invalid_host"]).is_displayed())
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_hostname'],section=get_section,ignore_hidden=True).set(org_host)
        
        self.step.genStep("send data into inputbox 'password and send different password")
        pwd = genRandomChar(str_type = "alphabet",length=6)
        con_pwd = genRandomChar(str_type = "alphabet",length=9)
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_pwd'],section=get_section,ignore_hidden=True).set(pwd)
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_conf_pwd'],section=get_section,ignore_hidden=True,num=2).set(con_pwd)
        self.report.be.link(ui_name=self.report.el_appliance['link next'],section=get_section).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el_appliance["text invalid_pwd"]).is_displayed())
        self.report.be.icon(attr=self.report.el_appliance['icon close'],section=get_section).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
