import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.restartgmsapp,
    pytest.mark.test_restart_gms_app_user_role,
    pytest.mark.userrole,
    pytest.mark.sanity_test
]
class TestRestartGmsAppUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Restart GMS Application
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.rs = RestartGmsApp()
        self.init_el = self.rs.be.el['initialization']
        self.common_el = self.rs.be.el['common_element']
        self.login = Login()
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.menu.open(self.rs.menu_nav[0],self.rs.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.rs.be.button(ui_name=self.rs.el['button ok']).click(1)
            self.step.genStep("Verify that the '%s' user can restart GMS application." % self.rs.be.el['gms_user_management']['text role_net_mgmt'])
            self.rs.be.wait(60).until(self.rs.be.ec.invisibility_of_element_located(self.rs.be.icon(attr=self.common_el['icon wait_dialog'],comment='Waiting Dialog').xpath))
            time.sleep(20)
            self.rs.be.wait(180).until(self.rs.be.ec.element_to_be_clickable(self.rs.be.button(ui_name=self.rs.be.el['gms_login']['button login']).xpath))
            assert_true(self.login.login(user,user))
            self.rs.be.wait(3).until(self.rs.be.ec.invisibility_of_element_located(self.rs.be.icon(attr=self.common_el['icon wait_dialog'],comment='Waiting Dialog').xpath))
            web_info = self.login.getbriefInfo()
            self.step.genStep("Verify that the server is boot up.")
            assert_true(compare_uptime('0s', web_info["Uptime"], 180))
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.rs.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.rs.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.rs.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_restartGmsAppUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.rs.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.rs.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
