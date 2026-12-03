import pytest
import lab_credentials
from api.common.gms_dependency import *
import random
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.usermanagement,
    pytest.mark.test_user_mgmt_change_pwd_status
]
class TestUserMgmtChangePwdStatus(unittest.TestCase):
    """
    Verify that password and status can be changed and work properly
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        time.sleep(15)
        self.menu = Menu()
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        self.um = UserManagement()
        self.um.waitWaitingDialogInvisiable()
    
    def __save(self,expected_msg):
        self.um.be.button(ui_name=self.um.el['button apply']).click(1.5)
        self.um.be.wait(10).until(self.um.be.ec.invisibility_of_element_located(self.um.be.icon(attr=self.um.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.um.be.text(ui_name=expected_msg).is_displayed())
        self.um.waitWaitingDialogInvisiable()
        
    def __Login(self,user,pwd):
        self.step.genStep("Logout GMS. Login GMS via user(%s) with password(%s)." % (user,pwd))
        self.um.be.button(ui_name=self.um.el['button close']).click(1)
        Logout().logout()
        assert_true(Login().login(user,pwd))
        time.sleep(15)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        self.um.waitWaitingDialogInvisiable()
        time.sleep(3)
    
    def test_userMgmtChangePwdStatus(self):
        self.step.genStep("Add a new user and save.")
        net_mgmt_pwd = lab_credentials.get('test_user_password_prefix') + genRandomChar('alphabet',5)
        self.net_mgmt_user = genRandomChar('alphabet',8)
        email_mgmt = '<redacted-email>'
        
        self.um.be.button(ui_name=self.um.el['button add_new_user']).click(1)
        self.um.be.inputbox(ui_name=self.um.el['inputbox user_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(self.net_mgmt_user)
        self.um.be.inputbox(ui_name=self.um.el['inputbox password'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(net_mgmt_pwd)
        self.um.be.inputbox(ui_name=self.um.el['inputbox repeat_pass'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(net_mgmt_pwd)
        self.um.be.button(ui_name=self.um.el['button add'],section=self.um.el['section add_user']).click(1)
        self.um.be.wait(10).until(self.um.be.ec.invisibility_of_element_located(self.um.be.icon(attr=self.um.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.um.be.text(ui_name=self.um.el['text save_successful_msg']).is_displayed())
        
        self.__Login(self.net_mgmt_user,net_mgmt_pwd)

        self.step.genStep("Change the password of user(%s)." % self.net_mgmt_user)
        pwd = lab_credentials.get('test_user_password_prefix') + genRandomChar('alphabet',5)
        self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
        self.um.tb.select(row = self.net_mgmt_user,column=self.um.el['table edit'],click=1)
        self.um.be.inputbox(ui_name=self.um.el['inputbox password'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(pwd)
        self.um.be.inputbox(ui_name=self.um.el['inputbox repeat_pass'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(pwd)
        self.um.be.button(ui_name=self.um.el['button apply'],section=self.um.el['section modify_user']).click(1)

        self.__Login(self.net_mgmt_user,pwd)
        
        self.step.genStep("Change the status of user(%s)." % self.net_mgmt_user)
        self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
        self.um.tb.select(row = self.net_mgmt_user,column=self.um.el['table edit'],click=1)
        self.um.be.select(ui_name=self.um.el['select status'],section=self.um.el['section modify_user']).set('Inactive')
        self.um.be.button(ui_name=self.um.el['button apply'],section=self.um.el['section modify_user']).click(1)
        self.um.be.button(ui_name=self.um.el['button close'],section=self.um.el['text title']).click(1)
        
        self.step.genStep("Logout GMS. Verify the user(%s) can not be login." % self.net_mgmt_user)
        Logout().logout()
        assert_false(Login().login(self.net_mgmt_user,pwd))
        
        self.step.genStep("Login GMS via %s." % self.drive_data['admin_profile'][0])
        assert_true(Login().login())
        time.sleep(15)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        self.um.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify the status of user(%s) is 'Inactive'" % self.net_mgmt_user)
        assert_true([self.net_mgmt_user,'Inactive'] in self.um.tb.data(columns=[self.um.el['table username'],self.um.el['table status']]))
        
        self.step.genStep("Delete the new entry and save.")
        self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
        self.um.tb.delete(row=self.net_mgmt_user)
        self.__save(self.um.el['text save_successful_msg'])
        self.um.be.button(ui_name=self.um.el['button close'],section=self.um.el['text title']).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
