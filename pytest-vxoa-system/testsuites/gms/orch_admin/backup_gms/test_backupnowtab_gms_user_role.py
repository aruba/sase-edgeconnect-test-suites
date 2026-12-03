import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.backupgms,
    pytest.mark.test_backupnowgms_user_role,
    pytest.mark.userrole
]
class TestBackupNowgmsUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Backup Now GMS
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.page = BackupNowGMSTab()
        self.init_el = self.page.be.el['initialization']
        self.common_el = self.page.be.el['common_element']
        self.login = Login()
        
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_backupnow'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the setting page." % self.page.be.el['gms_user_management']['text role_net_mgmt'])
            self.page.be.text(ui_name=self.page.el['text title']).is_displayed()
            self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click()
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.page.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.page.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.page.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_backupnowgmsUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.page.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.page.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
