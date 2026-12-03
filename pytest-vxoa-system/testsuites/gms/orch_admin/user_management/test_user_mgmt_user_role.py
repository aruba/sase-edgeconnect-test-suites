import pytest
import lab_credentials
from api.common.gms_dependency import *
import random
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.usermanagement,
    pytest.mark.test_user_mgmt_user_role
]
class TestUserMgmtUserRole(unittest.TestCase):
    """
    Verify that user role work properly
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.um = UserManagement()
        self.init_el = self.um.be.el['initialization']
        self.common_el = self.um.be.el['common_element']
        time.sleep(15)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])

    def __save(self,expected_msg):
        self.um.be.button(ui_name=self.um.el['button apply']).click(1)
        self.um.be.wait(10).until(self.um.be.ec.invisibility_of_element_located(self.um.be.icon(attr=self.um.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.um.be.text(ui_name=expected_msg).is_displayed())
        self.um.waitWaitingDialogInvisiable()
        
    def __Login(self,user,pwd):
        self.step.genInfo("Logout GMS. Login GMS via user(%s) with password(%s)." % (user,pwd))
        self.um.be.button(ui_name=self.um.el['button close']).click(1)
        Logout().logout()
        assert_true(Login().login(user,pwd))
        self.user_row = user
        time.sleep(15)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        
    def test_userMgmtUserRole(self):
        self.step.genStep("Add 1 new users and save.")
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
        
        self.step.genStep("Verify the %s user can change the settings." % self.init_el['text mgmt_user'])
        self.__Login(self.init_el['text mgmt_user'],self.init_el['text mgmt_user'])
        self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
        self.um.tb.select(row = self.net_mgmt_user,column=self.um.el['table edit'],click=1)
        self.um.be.inputbox(ui_name=self.um.el['inputbox first_name'],section=self.um.be.icon(attr=self.um.el['icon add_user'],ignore_hidden=True).xpath).set(self.net_mgmt_user)
        self.um.be.button(ui_name=self.um.el['button modify_app'],section=self.um.el['section modify_user']).click(1)
        self.um.tb.delete(row=self.net_mgmt_user)
        self.__save(self.um.el['text save_successful_msg'])
        
        self.step.genStep("Verify the monitor user can not open the pages.")
        self.__Login(self.init_el['text mon_user'],self.init_el['text mon_user'])
        assert_true(self.um.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
        self.um.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)

    def tearDown(self):
        try:
            self.__Login(self.drive_data['admin_profile'][0],self.drive_data['admin_profile'][0])
            self.um.be.inputbox(ui_name=self.um.el['inputbox search'], section=self.um.el['text title']).set(self.net_mgmt_user)
            self.um.tb.delete(row=self.net_mgmt_user)
            self.__save(self.um.el['text save_successful_msg'])
            self.um.be.button(ui_name=self.um.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
