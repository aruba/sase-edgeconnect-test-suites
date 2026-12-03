import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.usermanagement,
    pytest.mark.test_admin_um_users_enable_disable_user
]
class TestAdminUsersEnableDisableUser(unittest.TestCase):
    """
    Enable/Disable user's 'Enabled' status
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.login = Login()
        self.logout = Logout()
        assert_true(self.login.login())
        self.usr = AdminUMUsers()
        
    def __config(self,enabled=True):
        self.usr.menu.select()
        self.step.genStep("%s %s user." % ("Enable" if enabled else "Disable",self.monitor_user))
        self.usr.ua_tb.set(row=self.monitor_user,value={self.usr.el['table ua_enabled']:enabled})
        time.sleep(1)
        self.usr.be.button(ui_name = self.usr.el['button apply']).click(3)
        self.logout.logout()

    def test_adminUsersEnableDisableUser(self):
        self.monitor_user = self.drive_data["defaultuser"][1]
        self.__config(enabled=False)
        self.step.genStep("Verify %s user can not login VXOA." % self.monitor_user)
        assert_false(self.login.login(self.monitor_user,self.monitor_user))
        
        assert_true(self.login.login())
        self.__config(enabled=True)
        self.step.genStep("Verify %s user can login VXOA." % self.monitor_user)
        assert_true(self.login.login(self.monitor_user,self.monitor_user))
        
        
    def tearDown(self):
        try:
            self.logout.logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
