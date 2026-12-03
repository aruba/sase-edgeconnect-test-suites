import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_subnet_default_view
]
class TestConfigurationWizardSubnetDefaultView(unittest.TestCase):
    """
    Verify the default view of configuration wizard sunbet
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
        self.help_link = True

    def test_ConfigurationWizardBasicDefaultView(self):
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)

        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_subnet['icon whole_page'],ignore_hidden=True).xpath     
     
        for i in range(2):
            i += 1
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
            
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el_subnet,['checkbox def_','text def_','button def_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=get_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el_subnet['icon close'],section=get_section).is_displayed())
        
        self.help_section = self.report.be.icon(attr=self.report.el_subnet['icon add_subnet'],ignore_hidden=True).xpath  
        if self.help_link:
            common_el = self.report.be.el['common_element']
            self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
            self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
            assert_true(self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text title']).is_displayed())
            
            self.step.genInfo("Click the help link, and check the help content is displayed.")
            self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text title']).click()
            assert_true(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.report.el['text title']).is_displayed())
            
            self.step.genInfo("Click the help link, and check the help content is disappeared.")
            self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text title']).click()
            assert_false(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.report.el['text title']).is_displayed())
        
        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(self.report.be.dict_filter(self.report.el_subnet, ['table ']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
        self.step.genStep("verify the link is displayed and disabled or enabled")    
        prev = self.report.be.link(ui_name = self.report.el_subnet['link previous'], section = get_section)
        next = self.report.be.link(ui_name = self.report.el_subnet['link next'], section = get_section)
        apply = self.report.be.link(ui_name = self.report.el_subnet['link apply'], section = get_section)
        assert_false('Disabled' in prev.attr_class)
        assert_false('Disabled' in next.attr_class)
        assert_true('Disabled' in apply.attr_class)
        
        self.report.be.icon(attr=self.report.el_subnet['icon close'],section=get_section).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
