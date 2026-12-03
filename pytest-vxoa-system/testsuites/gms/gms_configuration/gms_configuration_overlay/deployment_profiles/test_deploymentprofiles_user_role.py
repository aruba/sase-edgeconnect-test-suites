import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_user_role,
    pytest.mark.userrole
]
class TestDeploymentProfilesUserRole(unittest.TestCase):
    """
    sel-921:Verify that monitor user cannot add/edit deployment profiles
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.dp = DeploymentProfiles()
        self.init_el = self.dp.be.el['initialization']
        self.common_el = self.dp.be.el['common_element']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        self.menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        self.dp.waitWaitingDialogInvisiable()
        name = genRandomChar('alphabet', 8)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.dp.addProfile(name)
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can add deployment profiles." % self.init_el['text mgmt_user'])
            assert_true(name in self.dp.be.select(ui_name=self.dp.el['select def_profile_name'], section=tab_container).options)
        else:
            self.step.genStep("Verify that the '%s' user can not add deployment profiles." % self.init_el['text mon_user'])
            assert_true(self.dp.be.text(ui_name=self.common_el['text no_permission']).is_displayed())
            self.dp.be.button(ui_name=self.dp.el['button cancel'], section=self.dp.el['section add_profile']).click(1)
            assert_false(name in self.dp.be.select(ui_name=self.dp.el['select def_profile_name'], section=tab_container).options)
            Logout().logout()
            
    def test_DeploymentProfilesUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.init_el['text mon_user'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.init_el['text mgmt_user'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
