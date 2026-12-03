import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.restore,
    pytest.mark.test_restore_user_role,
    pytest.mark.userrole
]
class TestRestoreUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Restore
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.rs = RestoreApp()
        self.init_el = self.rs.be.el['initialization']
        self.common_el = self.rs.be.el['common_element']
        self.login = Login()
        self.app = ApMgmGlobals.getAppliance()
        self.test_app = "%s (%s)" % (self.app["mgmt_addr"],self.app["name"].upper())
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.tree.select(self.test_app)
        time.sleep(1)
        self.menu.open(self.menu.el['link administration'],self.menu.el['link mtn_mgmt_restore'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.rs.be.el['gms_user_management']['text role_net_mgmt'],self.menu.el['link mtn_mgmt_restore']))
            assert_true(self.rs.be.text(ui_name=self.rs.elr['text def_reboot']).is_displayed())
            self.rs.be.button(ui_name=self.rs.elr['button close']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.rs.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.rs.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.rs.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_restoreUserRole(self):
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
