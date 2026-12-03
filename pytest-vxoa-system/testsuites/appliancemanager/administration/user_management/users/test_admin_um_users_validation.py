import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.usermanagement,
    pytest.mark.test_admin_um_users_validation
]
class TestAdminUsersValidation(unittest.TestCase):
    """
    'Administration - Users' page validation test.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.usr = AdminUMUsers()
        
    def __verify(self,expect_msg):
        self.step.genStep("Verify the error message '%s' is displayed." % expect_msg)
        assert_true(self.usr.be.text(ui_name=expect_msg).is_displayed())
        
        self.step.genStep("Verify the status of buttons are correct.")
        time.sleep(1)
        for btn in [self.usr.el['button def_add'],self.usr.el['button apply']]:
            self.step.genInfo("Verify the '%s' button is disabled." % btn)
            assert_false(self.usr.be.button(ui_name=btn).is_enabled())
        self.step.genInfo("Verify the '%s' button is enabled." % self.usr.el['button cancel'])
        assert_true(self.usr.be.button(ui_name=self.usr.el['button cancel']).is_enabled())
        
    def test_adminUsersValidation(self):
        self.step.genStep("Click '%s' button to add a new user." % self.usr.el['button def_add'])
        self.usr.be.button(ui_name=self.usr.el['button def_add']).click(1)
        
        self.step.genStep("Input user name more than 65 characters.")
        self.usr.ua_tb.set(value={self.usr.el['table ua_user_name']:genRandomChar("alphabet",65)})
        self.__verify(self.usr.el['text username_max_len_msg'])
        
        self.step.genStep("Clear the user name field.")
        self.usr.ua_tb.set(value={self.usr.el['table ua_user_name']:''})
        self.usr.ua_tb.set(value={self.usr.el['table ua_user_name']:'\ue003'})
        self.__verify(self.usr.el['text username_empty_msg'])
        
        self.step.genStep("Set user name as special characters.")
        self.usr.ua_tb.set(value={self.usr.el['table ua_user_name']:genRandomChar("spec_char",5)})
        self.__verify(self.usr.el['text username_spec_char_msg'])
        
        self.step.genStep("Set user name as hidden user names - %s." % self.drive_data["hidden_username"])
        for usr in self.drive_data["hidden_username"]:
            self.usr.ua_tb.set(value={self.usr.el['table ua_user_name']:usr})
            self.__verify(self.usr.el['text hidden_username_msg'])
        
        self.step.genStep("Add a existed user name.")
        self.usr.ua_tb.set(value={self.usr.el['table ua_user_name']:self.drive_data["defaultuser"][0]})
        self.__verify(self.usr.el['text existed_username_msg'])
        
        self.step.genStep("Set password and confirm password as different character.")
        self.usr.ua_tb.set(value=[genRandomChar("alphabet",5),None,genRandomChar("alphabet",5),genRandomChar("alphabet",6)])
        self.__verify(self.usr.el['text pwd_not_confirm_msg'])
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
