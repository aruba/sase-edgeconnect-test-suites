import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configurationwizard,
    pytest.mark.test_configurationwizard_rcmd_default_view,
    pytest.mark.sanity_test
]
class TestConfigurationwizardRecommendedDefaultView(unittest.TestCase):
    """
    sel-1267:Verify configuration wizard default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = ConfigurationWizard()
        self.app = ApMgmGlobals.getAppliance()
        
    def test_ConfigurationwizardRecommendedDefaultView(self):
        self.tree = DynaTree()  
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        self.step.genStep("choose one appliance then open the configuration wizard")
        self.gmsrest = GmsRest()
        self.gmsrest.delDeploymentProfile()
    
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden=True).xpath
        
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el,'text def_').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
            
        assert_true(self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.el_section).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.el_section).is_enabled())
        
        assert_true(self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).is_displayed())
        self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).click()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
        
