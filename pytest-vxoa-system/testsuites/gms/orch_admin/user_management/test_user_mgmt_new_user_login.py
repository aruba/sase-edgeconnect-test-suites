import pytest
import lab_credentials
from api.common.gms_dependency import *
import random
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.usermanagement,
    pytest.mark.test_user_mgmt_new_user_login
]
class TestUserMgmtNewUserLogin(unittest.TestCase):
    """
    Verify the new user can login GMS
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        time.sleep(20)
        self.menu = Menu()
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        self.um = UserManagement()
    
    def __save(self,expected_msg):
        self.um.be.button(ui_name=self.um.el['button apply']).click(1)
        self.um.be.wait(10).until(self.um.be.ec.invisibility_of_element_located(self.um.be.icon(attr=self.um.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.um.be.text(ui_name=expected_msg).is_displayed())
        self.um.waitWaitingDialogInvisiable()
        
    def __Login(self,user,pwd):
        self.step.genStep("Logout GMS. Login GMS via user(%s)." % user)
        self.um.be.button(ui_name=self.um.el['button close']).click(1)
        Logout().logout()
        assert_true(Login().login(user,pwd))
        time.sleep(15)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
    
    def test_userMgmtNewUserLogin(self):
        self.step.genStep("Add a new user and save.")
        net_mgmt_pwd = lab_credentials.get('test_user_password_prefix') + genRandomChar('alphabet',5)
        self.net_mgmt_user = genRandomChar('alphabet',8)
        email_mgmt = '<redacted-email>'
        
        self.um.be.button(ui_name=self.um.el['button add_new_user']).click(1)
        self.um.be.inputbox(ui_name=self.um.el['inputbox user_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(self.net_mgmt_user)
        self.um.be.inputbox(ui_name=self.um.el['inputbox password'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(net_mgmt_pwd)
        self.um.be.inputbox(ui_name=self.um.el['inputbox repeat_pass'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(net_mgmt_pwd)
        self.um.be.button(ui_name=self.um.el['button add'],section=self.um.el['section add_user']).click(1)
        self.um.waitWaitingDialogInvisiable(3)
        assert_true(self.um.be.text(ui_name=self.um.el['text save_successful_msg']).is_displayed())
        
        self.__Login(self.net_mgmt_user,net_mgmt_pwd)

        self.step.genStep("Verify the user which is logoned can not be deleted.")
        self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
        self.um.tb.delete(row=self.net_mgmt_user)
        self.__save(self.um.el['text user_logon_error_msg'] % self.net_mgmt_user)
        self.um.be.button(ui_name=self.um.el['button cancel']).click(1)
        assert_true(self.net_mgmt_user in list(map(list, list(zip(*self.um.tb.data(columns=self.um.el['table username'])))))[0])
        self.__Login(self.drive_data['admin_profile'][0],self.drive_data['admin_profile'][0])
        
        self.step.genStep("Delete the new user(%s)." % self.net_mgmt_user)
        self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
        self.um.tb.delete(row=self.net_mgmt_user)
        self.__save(self.um.el['text save_successful_msg'])
        self.um.be.button(ui_name=self.um.el['button close']).click(1)
        
        self.step.genStep("Logout GMS. Verify the user(%s) can not be login." % self.net_mgmt_user)
        Logout().logout()
        assert_false(Login().login(self.net_mgmt_user,net_mgmt_pwd))
        
    def tearDown(self):
        try:
            pass
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
