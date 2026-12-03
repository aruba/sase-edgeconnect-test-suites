import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.bypass,
    pytest.mark.test_bypass_user_role,
    pytest.mark.userrole
]
class TestBypassUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Bypass
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.bp = Bypass()
        self.init_el = self.bp.be.el['initialization']
        self.common_el = self.bp.be.el['common_element']
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.tree.el['link tree_root'])
        time.sleep(1)
        self.menu.open(self.bp.menu_nav[0], self.bp.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can set bypass." % self.bp.be.el['gms_user_management']['text role_net_mgmt'])
            self.bp.be.button(ui_name=self.bp.el['button bypass']).click(1)
            time.sleep(10)
            assert_true(self.bp.el['text bypass_completed'] in self.bp.be.icon(attr=self.common_el['icon dialog_status'],comment='Status').text)
            self.bp.be.button(ui_name=self.bp.el['button close']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.bp.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.bp.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.bp.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_bypassUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.bp.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.bp.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
