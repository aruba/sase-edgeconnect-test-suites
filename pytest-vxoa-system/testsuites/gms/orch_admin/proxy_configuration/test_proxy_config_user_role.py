import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.proxy_config,
    pytest.mark.test_proxy_config_user_role,
    pytest.mark.userrole
]
class TestProxyConfigUserRole(unittest.TestCase):
    """
    GMS-10644:Verify other user works well for page "Proxy Configuration".
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.gms_menu = Menu()
        self.pc = ProxyConfiguration()
        self.init_el = self.pc.be.el['initialization']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        self.gms_menu.open(self.pc.menu_nav[0], self.pc.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Change setting of use proxy and save." )
            ckb_up = self.pc.be.checkbox(ui_name=self.pc.el['checkbox def_proxy'])
            ckb_up.click(0.5)
            ckb_up.click(0.5)
            self.pc.be.button(ui_name=self.pc.el['button def_apply']).click(0.5)
            
            self.step.genStep("Verify successful message is given." )
            assert_true(self.pc.be.text(ui_name=self.pc.el['text apply_success']).is_displayed())
            
            self.step.genStep('Retore the setting.')
            self.pc.be.button(ui_name=self.pc.el['button def_close']).click(0.5)
            
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.pc.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.pc.be.text(ui_name=self.pc.be.el['common_element']['text no_permission_dialog'], section=self.pc.el['text def_dialog_title']).is_displayed())
            self.pc.be.button(ui_name=self.pc.el['button def_close']).click()
            Logout().logout()
            
    def test_ProxyConfigUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.pc.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.pc.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning('Exception: %s' % e)
        finally:
            Sel().quit()
