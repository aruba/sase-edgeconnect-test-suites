import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.erasenetworkmemory,
    pytest.mark.test_erase_user_role,
    pytest.mark.userrole
]
class TestEraseUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Erase Network Memory
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.enm = EraseNetworkMemory()
        self.init_el = self.enm.be.el['initialization']
        self.common_el = self.enm.be.el['common_element']
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.tree.el['link tree_root'])
        time.sleep(1)
        self.menu.open(self.menu.el['link administration'],self.menu.el['link mtn_erase_net_mem'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can erase network memory." % self.enm.be.el['gms_user_management']['text role_net_mgmt'])
            self.enm.be.button(ui_name=self.enm.el['button erase']).click(1)
            self.enm.be.wait(300).until(self.enm.be.ec.text_to_be_present_in_element(self.enm.be.icon(attr=self.common_el['icon dialog_status'],comment='Status').xpath,self.enm.el['text erase_completed']))
            self.enm.be.button(ui_name=self.enm.el['button close']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.enm.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.enm.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.enm.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_eraseUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.enm.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.enm.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
