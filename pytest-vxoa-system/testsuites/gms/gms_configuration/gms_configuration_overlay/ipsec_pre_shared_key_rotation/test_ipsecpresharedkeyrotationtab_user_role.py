import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.ipsec_pre_shared_key_rotation,
    pytest.mark.test_IpsecPresharedKeyRotationtab_user_role
]
class TestIpsecPresharedKeyRotationtabUserRole(unittest.TestCase):
    """
    Verify IpsecPresharedKeyRotationtab user role works properly 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.report = IpsecPresharedKeyRotationtab()
        self.el = self.report.be.el['gms_ipsec_preshared_key_rotation']
        self.init_el = self.report.be.el['initialization']
        self.common_el = self.report.be.el['common_element']

    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(1)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can click edit " % self.report.be.el['gms_user_management']['text role_net_mgmt'])
            self.report.be.link(ui_name=self.report.el['link edit'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).click(1)
            self.report.be.button(ui_name=self.report.el['button cancel'], section=self.report.be.icon(attr=self.report.el['icon mi_dialog'], num=2).xpath).click(1)
            self.report.be.button(ui_name=self.report.el['button cancel'], section=self.report.be.icon(attr=self.report.el['icon mi_dialog'], num=1).xpath).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open this page." % self.report.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.report.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.report.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_IpsecPresharedKeyRotationtab_user_role(self):
        self.step.genStep("Login GMS via '%s' user." % self.report.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.report.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
