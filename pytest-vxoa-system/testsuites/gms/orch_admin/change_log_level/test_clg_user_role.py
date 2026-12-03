import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.change_log_level,
    pytest.mark.test_clg_user_role,
    pytest.mark.userrole
]
class TestChangeLogLevelUserRole(unittest.TestCase):
    """
    GMS-10625:Verify other user works well for page "Change Log Level".
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.gms_menu = Menu()
        self.cll = ChangeLogLevel()
        self.init_el = self.cll.be.el['initialization']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        self.gms_menu.open(self.cll.menu_nav[0], self.cll.menu_nav[1])
        
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Change the log level to others and save." )
            slt_ll = self.cll.be.select(ui_name=self.cll.el['select def_log_level'])
            cur_val = slt_ll.value
            opts = slt_ll.options
            opts.remove(cur_val)
            new_val = random.choice(opts)
            slt_ll.set(new_val)
            self.cll.be.button(ui_name=self.cll.el['button def_save']).click(0.5)
            
            self.step.genStep("Verify successful message is given." )
            msg = self.cll.el['text success_msg'] + ' ' + new_val
            assert_true(self.cll.be.text(ui_name=msg).is_displayed())
            
            self.step.genStep('Retore the setting.')
            self.gms_menu.open(self.cll.menu_nav[0], self.cll.menu_nav[1])
            self.cll.be.select(ui_name=self.cll.el['select def_log_level']).set('INFO')
            self.cll.be.button(ui_name=self.cll.el['button def_save']).click(0.5)
            
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.cll.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.cll.be.text(ui_name=self.cll.be.el['common_element']['text no_permission_dialog'], section=self.cll.el['text def_title_cll']).is_displayed())
            self.cll.be.button(ui_name=self.cll.el['button def_close'], section=self.cll.el['text def_title_cll']).click()
            Logout().logout()
            
    def test_ChangeLogLevelUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.cll.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.cll.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
