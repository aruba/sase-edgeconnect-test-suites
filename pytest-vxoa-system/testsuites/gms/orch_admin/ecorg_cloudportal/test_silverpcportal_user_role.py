import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.silverpcportal,
    pytest.mark.test_silverpcportal_user_role
]
class TestsilverpcportalUserrole(unittest.TestCase):
    """
    Verify user role works properly -- Ecorg cloud portal
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.sp = SilverpcPortal()
        self.init_el = self.sp.be.el['initialization']
        self.common_el = self.sp.be.el['common_element']

    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.menu.open(self.sp.menu_nav[0],self.sp.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.sp.be.el['gms_user_management']['text role_net_mgmt'],self.sp.menu_nav[1]))
            assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_host'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
            self.sp.be.button(ui_name=self.sp.el['button def_close'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.sp.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.sp.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.sp.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_silverpcportalUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.sp.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.sp.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
