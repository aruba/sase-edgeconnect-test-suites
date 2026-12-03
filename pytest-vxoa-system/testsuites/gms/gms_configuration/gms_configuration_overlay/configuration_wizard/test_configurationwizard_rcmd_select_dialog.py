import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configurationwizard,
    pytest.mark.test_configurationwizard_rcmd_select_dialog
]
class TestConfigurationwizardRecommendedSelectDialog(unittest.TestCase):
    """
    sel-1266:Verify that Configuration Wizard can be launched only when one appliance is selected
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        gmsrest = GmsRest()
        gmsrest.delDeploymentProfile()
        
    def test_ConfigurationwizardRecommendedSelectDialog(self):
        report = ConfigurationWizard()
        menu = Menu()
        tree = DynaTree()
        self.step.genStep("Select multiple appliances, open Configuration Wizard menu.")
        tree.select(tree.el['link tree_root'])
        menu.open(report.menu_nav[0],report.menu_nav[1])
        self.step.genStep("Verify 'Please select only one appliance' dialog")
        assert_true(report.be.text(ui_name=report.el['text select_appliance'], section=report.el['section select_appliance']).is_displayed())
        report.be.button(ui_name=report.el['button close']).click()
        self.step.genStep("Deselect all appliances, open Configuration Wizard menu.")
        tree.disselect(tree.el['link tree_root'])
        menu.open(report.menu_nav[0],report.menu_nav[1])
        self.step.genStep("Verify 'Please select only one appliance' dialog")
        assert_true(report.be.text(ui_name=report.el['text select_appliance'], section=report.el['section select_appliance']).is_displayed())
        report.be.button(ui_name=report.el['button close']).click()
        self.step.genStep("Select only one appliance, open Configuration Wizard menu.")
        apps = tree.getAppliances()
        tree.select(apps[0])
        menu.open(report.menu_nav[0],report.menu_nav[1])
        self.step.genStep("Verify 'Recommended Configuration' dialog")
        assert_true(report.be.text(ui_name=report.el['text rcmd_cfg']).is_displayed())
        report.be.icon(attr=report.el['icon close'],section=report.be.icon(attr=report.el['icon whole_page'],ignore_hidden=True).xpath).click()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
        
