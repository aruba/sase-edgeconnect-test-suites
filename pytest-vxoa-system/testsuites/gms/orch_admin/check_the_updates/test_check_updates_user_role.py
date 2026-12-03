import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.checkupdates,
    pytest.mark.test_check_updates_user_role,
    pytest.mark.userrole,
    pytest.mark.sanity_test
]
class TestCheckUpdatesUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Check for Updates
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.cu = CheckUpdates()
        self.init_el = self.cu.be.el['initialization']
        self.common_el = self.cu.be.el['common_element']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_check_update'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.cu.be.el['gms_user_management']['text role_net_mgmt'],self.menu.el['link ga_check_update']))
            assert_true(self.cu.be.icon(attr=self.cu.el['icon main_dlg']).is_displayed())
            self.cu.be.button(ui_name=self.cu.el['button cl_ose'],section=self.cu.el['section dialog']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.cu.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.cu.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.cu.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_checkUpdatesUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.cu.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.cu.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
