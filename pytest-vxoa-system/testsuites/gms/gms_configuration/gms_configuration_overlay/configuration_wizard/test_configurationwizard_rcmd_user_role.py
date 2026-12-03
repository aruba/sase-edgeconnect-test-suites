import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configurationwizard,
    pytest.mark.test_configurationwizard_rcmd_user_role
]
class TestConfigurationwizardRecommendedUserRole(unittest.TestCase):
    """
    sel-1272:Verify that monitor user cannot open configuration wizard
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.cw = ConfigurationWizard()
        self.init_el = self.cw.be.el['initialization']
        self.common_el = self.cw.be.el['common_element']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        tree = DynaTree()
        apps = tree.getAppliances()
        tree.select(apps[0])
        self.menu.open(self.cw.menu_nav[0],self.cw.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open configuration wizard" % user)
            assert_true(self.cw.be.button(ui_name=self.cw.el['button def_continue']).is_displayed())
            self.cw.be.icon(attr=self.cw.el['icon close'],section=self.cw.be.icon(attr=self.cw.el['icon whole_page'],ignore_hidden=True).xpath).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open configuration wizard" % user)
            assert_true(self.cw.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.cw.be.button(ui_name=self.cw.el['button close']).click(1)
            Logout().logout()

    def test_ConfigurationwizardRecommendedUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.init_el['text mon_user'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.init_el['text mgmt_user'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
