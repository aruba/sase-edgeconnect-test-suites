import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.checkupdates,
    pytest.mark.test_switch_version_user_role,
    pytest.mark.userrole,
    pytest.mark.sanity_test
]
class TestSwitchVersionUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Switch Software Version
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.sv = SwitchVersion()
        self.init_el = self.sv.be.el['initialization']
        self.common_el = self.sv.be.el['common_element']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_switch_version'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.sv.be.el['gms_user_management']['text role_net_mgmt'],self.menu.el['link ga_switch_version']))
            assert_true(self.sv.be.button(ui_name=self.sv.el['button switch']).is_displayed())
            self.sv.be.button(ui_name=self.sv.el['button close']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.sv.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.sv.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.sv.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_switchVersionUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.sv.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.sv.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
