import pytest
import lab_credentials
from api.common.gms_dependency import *
import random
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.usermanagement,
    pytest.mark.test_user_mgmt_validation
]
class TestUserMgmtValidation(unittest.TestCase):
    """
    User Management validation test
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        time.sleep(15)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        self.um = UserManagement()
        
    def test_userMgmtValidation(self):
    
        self.step.genStep("Verify the '%s' field can not be empty." % self.um.el['inputbox auto_logout'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox auto_logout']).set('')
        assert_true(self.um.be.text(ui_name=self.um.el['text auto_invalid_msg']).is_displayed())
        
        self.step.genStep("Verify the '%s' field can not be invalid." % self.um.el['inputbox auto_logout'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox auto_logout']).set(genRandomChar('alphabet',8))
        assert_true(self.um.be.text(ui_name=self.um.el['text auto_invalid_msg']).is_displayed())
        self.um.be.inputbox(ui_name=self.um.el['inputbox auto_logout']).set('23')
        
        self.step.genStep("Verify the '%s' field can not be empty." % self.um.el['inputbox max_sessions'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox max_sessions']).set('')
        assert_true(self.um.be.text(ui_name=self.um.el['text max_invalid_msg']).is_displayed())
        self.step.genStep("Verify the '%s' field can not be invalid." % self.um.el['inputbox max_sessions'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox max_sessions']).set(genRandomChar('alphabet',4))
        assert_true(self.um.be.text(ui_name=self.um.el['text max_invalid_msg']).is_displayed())
        self.um.be.inputbox(ui_name=self.um.el['inputbox max_sessions']).set('50')
        
        net_mgmt_pwd = lab_credentials.get('test_user_password_prefix') + genRandomChar('alphabet',5)
        self.net_mgmt_user = genRandomChar('alphabet',8)
        email_mgmt = '<redacted-email>'
        
        self.step.genStep("Verify the '%s' field can not be duplicated." % self.um.el['inputbox user_name'])
        self.um.be.button(ui_name=self.um.el['button add_new_user']).click(1)
        self.um.be.inputbox(ui_name=self.um.el['inputbox user_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(self.drive_data['admin_profile'][0])
        assert_true(self.um.be.text(ui_name=self.um.el['text dup_username_msg']).is_displayed())
        
        self.step.genStep("Verify the '%s' field can not be empty." % self.um.el['inputbox user_name'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox user_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set('')
        assert_true(self.um.be.text(ui_name=self.um.el['text username_empty_msg']).is_displayed())
        
        self.step.genStep("Verify the '%s' field can not be invalid." % self.um.el['inputbox user_name'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox user_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(net_mgmt_pwd)
        assert_true(self.um.be.text(ui_name=self.um.el['text user_invalid']).is_displayed())
        
        self.step.genStep("Verify the '%s' field can not be long than 40." % self.um.el['inputbox user_name'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox user_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',42))
        assert_true(self.um.be.text(ui_name=self.um.el['text username_long_msg']).is_displayed())
        self.um.be.inputbox(ui_name=self.um.el['inputbox user_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(self.net_mgmt_user)
        
        self.step.genStep("Verify the '%s' field can not be long than 40." % self.um.el['inputbox first_name'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox first_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',42))
        assert_true(self.um.be.text(ui_name=self.um.el['text name_length_msg']).is_displayed())
        self.um.be.inputbox(ui_name=self.um.el['inputbox first_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',5))
        
        self.step.genStep("Verify the '%s' field can not be long than 40." % self.um.el['inputbox last_name'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox last_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',42))
        assert_true(self.um.be.text(ui_name=self.um.el['text name_length_msg']).is_displayed())
        self.um.be.inputbox(ui_name=self.um.el['inputbox last_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',5))

        self.step.genStep("Verify the '%s' field can not be invalid." % self.um.el['inputbox phone'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox phone'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',42))
        assert_true(self.um.be.text(ui_name=self.um.el['text phone_invalid_msg']).is_displayed())
        self.um.be.inputbox(ui_name=self.um.el['inputbox phone'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set('020-12345623')
        
        self.um.be.button(ui_name=self.um.el['button add'],section=self.um.el['section add_user']).click(1)
        assert_true(self.um.be.text(ui_name=self.um.el['text email_empty_msg']).is_displayed())
        
        self.step.genStep("Verify the '%s' field can not be invalid." % self.um.el['inputbox email'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox email'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',42))
        assert_true(self.um.be.text(ui_name=self.um.el['text email_msg']).is_displayed())
        
        self.step.genStep("Verify the '%s' field can not be empty." % self.um.el['inputbox email'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox email'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set('')
        self.um.be.checkbox(ui_name=self.um.el['checkbox step_verify'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(True)
        assert_true(self.um.be.text(ui_name=self.um.el['text email_add']).is_displayed())
        self.um.be.checkbox(ui_name=self.um.el['checkbox step_verify'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(False)
        
        self.step.genStep("Verify the '%s' field should  be fullfilling rule." % self.um.el['inputbox password'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox password'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',8))
        assert_true(self.um.be.text(ui_name=self.um.el['text pwd_mix_msg']).is_displayed())
        
        self.um.be.inputbox(ui_name=self.um.el['inputbox password'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(net_mgmt_pwd)
        
        self.step.genStep("Verify the '%s' column must match." % (self.um.el['inputbox repeat_pass']))
        self.um.be.inputbox(ui_name=self.um.el['inputbox repeat_pass'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(genRandomChar('alphabet',8))
        assert_true(self.um.be.text(ui_name=self.um.el['text pwd_match_msg']).is_displayed())

        self.um.be.inputbox(ui_name=self.um.el['inputbox repeat_pass'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(net_mgmt_pwd)
        self.um.be.button(ui_name=self.um.el['button add'],section=self.um.el['section add_user']).click(2)

        self.step.genStep("Delete the new user(%s)." % self.net_mgmt_user)
        self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
        self.um.tb.delete(row=self.net_mgmt_user)
        self.um.be.button(ui_name=self.um.el['button apply'],section=self.um.el['text title']).click(1)

    def tearDown(self):
        try:
            self.um.be.button(ui_name=self.um.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
