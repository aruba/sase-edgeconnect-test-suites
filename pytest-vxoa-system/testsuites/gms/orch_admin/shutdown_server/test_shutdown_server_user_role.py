import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.shutdownserver,
    pytest.mark.test_shutdown_server_user_role,
    pytest.mark.userrole,
    pytest.mark.sanity_test
]
class TestShutdownServerUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Shutdown Server
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.ss = ShutdownServer()
        self.init_el = self.ss.be.el['initialization']
        self.common_el = self.ss.be.el['common_element']
        self.login = Login()
        
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_shutdown_server'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the setting page." % self.ss.be.el['gms_user_management']['text role_net_mgmt'])
            assert_true(self.ss.be.text(ui_name=self.ss.el['text confirm_msg']).is_displayed())
            self.ss.be.button(ui_name=self.ss.el['button cancel']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.ss.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.ss.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.ss.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_shutdownServerUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.ss.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.ss.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
