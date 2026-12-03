import pytest
import lab_credentials
from api.common.gms_dependency import *
import random
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.usermanagement,
    pytest.mark.test_user_mgmt_add_del_user
]
class TestUserMgmtAddDelUser(unittest.TestCase):
    """
    Add/Delete a new user via the User Management
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        time.sleep(15)
        self.menu = Menu()
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        self.um = UserManagement()
        self.um.waitWaitingDialogInvisiable()
    
    def __verify(self,expected_data):
        self.step.genStep("Reopen the 'User Management' dialog.")
        self.um.be.button(ui_name=self.um.el['button close']).click(1)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])
        
        self.step.genStep("Verify the new entry is in the user table and correct.")
        actual_data = self.um.tb.data(columns=[self.um.el['table edit'],self.um.el['table create_time']],included=False)
        self.step.genInfo("Expected data: %s. Actual data: %s." % (expected_data,actual_data))
        assert_true(assertRecordsEqual(expected_data,actual_data))
        
    def test_userMgmtAddDelUser(self):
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
        
        self.__verify(self.um.tb.data(columns=[self.um.el['table edit'],self.um.el['table create_time']],included=False))
        
        self.step.genStep("Delete the new entry and save.")
        self.um.tb.delete(row=self.net_mgmt_user)
        self.um.be.button(ui_name=self.um.el['button apply']).click(1)
        
        self.__verify(self.um.tb.data(columns=[self.um.el['table edit'],self.um.el['table create_time']],included=False))
        self.um.be.button(ui_name=self.um.el['button close']).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
