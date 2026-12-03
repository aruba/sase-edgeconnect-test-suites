import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.sync,
    pytest.mark.test_sync_user_role,
    pytest.mark.userrole
]
class TestSyncUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Sync
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.rs = Sync()
        self.init_el = self.rs.be.el['initialization']
        self.common_el = self.rs.be.el['common_element']
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.tree.el['link tree_root'])
        time.sleep(1)
        self.menu.open(self.rs.menu_nav[0], self.rs.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can sync appliances." % self.rs.be.el['gms_user_management']['text role_net_mgmt'])
            self.rs.be.button(ui_name=self.rs.el['button sync']).click(1)
            assert_true(self.rs.be.text(ui_name=self.rs.el['text resync_queue']).is_displayed())
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.rs.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.rs.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.rs.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_syncUserRole(self):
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
