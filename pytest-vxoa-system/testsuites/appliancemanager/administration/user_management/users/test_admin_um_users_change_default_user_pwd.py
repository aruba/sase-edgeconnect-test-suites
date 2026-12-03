import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.usermanagement,
    pytest.mark.test_admin_um_users_change_default_user_pwd,
    pytest.mark.skip()
]
class TestAdminUsersChangeDefaultUserPwd(unittest.TestCase):
    """
    Verify the admin's and monitor's password can be changed.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.login = Login()
        self.logout = Logout()
        assert_true(self.login.login())
        self.usr = AdminUMUsers()
        app = ApMgmGlobals.getAppliance()
        self.mgmt_sess = ApplianceSession(app)
        self.app = ApMgmGlobals.getAppliance()
        self.s = ApplianceSession(app)
    def __config(self,profiles):
        self.usr.menu.select()
        self.step.genStep("Change settings.")
        for user,pwd in list(profiles.items()):
            self.step.genInfo("Set %s's password as '%s'." % (user,pwd))
            self.usr.ua_tb.set(row=user,value={self.usr.el['table ua_pwd']:pwd,self.usr.el['table ua_confirm_pwd']:pwd})
        time.sleep(2)
        self.usr.be.button(ui_name = self.usr.el['button apply']).click(5)
        self.logout.logout()
        
    def __verify(self, profiles):
        self.step.genStep("Verify the settings take effect.")
        for user,pwd in profiles:
            self.step.genInfo("Login appliance via '%s' user with password '%s'" % (user, pwd))
            assert_true(self.login.login(user,pwd))
            if user == self.monitor_user:
                self.logout.logout()

    def test_adminUsersChangeDefaultUserPwd(self):
        self.admin_user = self.drive_data["defaultuser"][0]
        self.monitor_user = self.drive_data["defaultuser"][1]
        self.__config({self.admin_user:self.drive_data['temp_pwd'][0]})
        self.__verify([[self.monitor_user,self.monitor_user],[self.admin_user,self.drive_data['temp_pwd'][0]]])
        
        self.__config({self.monitor_user:self.drive_data['temp_pwd'][0]})
        self.__verify([[self.monitor_user,self.drive_data['temp_pwd'][0]],[self.admin_user,self.drive_data['temp_pwd'][0]]])

        self.__config({self.admin_user:self.drive_data['temp_pwd'][1],self.monitor_user:self.drive_data['temp_pwd'][1]})
        self.__verify([[self.monitor_user,self.drive_data['temp_pwd'][1]],[self.admin_user,self.drive_data['temp_pwd'][1]]])
    
    def tearDown(self):
        try:
            self.logout.logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            resetAppPwd(self.mgmt_sess)
            self.mgmt_sess.close()
            resetAppPwd(self.s)
            self.s.close()
