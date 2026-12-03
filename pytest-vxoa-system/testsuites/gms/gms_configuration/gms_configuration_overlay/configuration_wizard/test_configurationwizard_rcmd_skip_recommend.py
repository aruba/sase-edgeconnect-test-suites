import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configurationwizard,
    pytest.mark.test_configurationwizard_rcmd_skip_recommend
]
class TestConfigurationwizardRecommendedSkipRecommend(unittest.TestCase):
    """
    sel-1270:Verify 'Appliance Wizard' is displayed if there are some deployment profiles configured
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_ConfigurationwizardRecommendedSkipRecommend(self):
        self.step.genStep("Add a deployment profile")
        self.gmsrest = GmsRest()
        self.gmsrest.addDeploymentProfile(genRandomChar('alphabet', 8))
        self.step.genStep("Select one appliance in tree")
        tree = DynaTree()
        apps = tree.getAppliances()
        tree.select(apps[0])
        self.step.genStep("Open Configuration Wizard menu")
        menu = Menu()
        report = ConfigurationWizard()
        menu.open(report.menu_nav[0],report.menu_nav[1])
        time.sleep(10)
        self.step.genStep("Verify dialog 'Appliance Wizard' is displayed")
        assert_true(report.be.text(ui_name=report.be.el['gms_configuration_wizard_step_1']['text def_title'],section=report.el['section app_wizard']).is_displayed())
        report.be.icon(attr=report.el['icon close'],section=report.el['section app_wizard']).click()

    def tearDown(self):
        try:
            self.gmsrest.delDeploymentProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
