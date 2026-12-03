import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_add_rename_delete
]
class TestDeploymentProfilesAddRenameDelete(unittest.TestCase):
    """
    sel-920:Verify user can add/rename/delete a profiles
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_DeploymentProfilesAddRenameDelete(self):
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.dp.addProfile(name1)
        self.step.genStep("Get deployment profiles from rest")
        rest = [x['name'] for x in getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)]
        self.step.genInfo("Deployment profiles from rest: %s" % rest)
        dp_select = self.dp.be.select(ui_name=self.dp.el['select def_profile_name'], section=tab_container)
        assert_equal(name1, dp_select.value)
        assert_true(name1 in rest)
        name2 = genRandomChar('alphabet', 8)
        self.step.genStep("Rename the deployment profile %s" % name2)
        self.dp.be.text(ui_name=self.dp.el['text rename'], section=tab_container).click(1)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox pro_name'], section=self.dp.el['section ren_profile']).set(name2)
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.dp.el['section ren_profile']).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Get deployment profiles from rest")
        rest = [x['name'] for x in getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)]
        self.step.genInfo("Deployment profiles from rest: %s" % rest)
        dp_select = self.dp.be.select(ui_name=self.dp.el['select def_profile_name'], section=tab_container)
        assert_equal(name2, dp_select.value)
        assert_false(name1 in dp_select.options)
        assert_true(name2 in rest)
        assert_false(name1 in rest)
        self.step.genStep("Delete the deployment profile")
        self.dp.delProfile(name2)
        self.step.genStep("Get deployment profiles from rest")
        rest = [x['name'] for x in getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)]
        self.step.genInfo("Deployment profiles from rest: %s" % rest)
        dp_select = self.dp.be.select(ui_name=self.dp.el['select def_profile_name'], section=tab_container)
        assert_false(name2 in dp_select.options)
        assert_false(name1 in dp_select.options)
        assert_false(name2 in rest)
        assert_false(name1 in rest)
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
