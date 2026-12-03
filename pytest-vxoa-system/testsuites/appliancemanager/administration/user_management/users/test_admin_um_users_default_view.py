import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.usermanagement,
    pytest.mark.test_admin_um_users_default_view
]
class TestAdminUsersDefaultView(unittest.TestCase):
    """
    Verify the default view of 'Administration - Users' page
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def __verifyUsers(self,username,editable_cols,uneditable_cols):
        self.step.genStep("Verify that the columns '%s' of '%s' user can be modified." % (editable_cols,username))
        for col in editable_cols:
            self.step.genInfo("Verify '%s' of '%s' user can be modified." % (col,username))
            assert_true(self.usr.ua_tb.select(row=username,column=col)['editable'])
            
        self.step.genStep("Verify that the columns '%s' of '%s' user can not be modified." % (uneditable_cols,username))
        for col in uneditable_cols:
            self.step.genInfo("Verify '%s' of '%s' user can not be modified." % (col,username))
            assert_false(self.usr.ua_tb.select(row=username,column=col)['editable'])

        self.step.genStep("Verify the '%s' user can not be deleted." % username)
        self.usr.ua_tb.select(row=username,column='')
        assert_true([username] in self.usr.ua_tb.data(columns=self.usr.el['table ua_user_name']))
        
    def test_adminUsersDefaultView(self):
        self.usr = AdminUMUsers()
        self.step.genStep("Verify the elements are displayed.")
        for key,val in list(self.usr.be.dict_filter(self.usr.el,['text active_sessions','text user_accounts','button def_add','button apply','button cancel']).items()):
            assert_true(self.usr.be.auto_detect(element_type=key,ui_name=val,section=self.usr.be.icon(attr=self.usr.el['section user_accounts']).xpath if key=='text user_accounts' else None).is_displayed())
        
        self.step.genStep("Verify the status of buttons are correct.")
        self.step.genInfo("Verify the '%s' button is enabled." % self.usr.el['button def_add'])
        assert_true(self.usr.be.button(ui_name=self.usr.el['button def_add']).is_enabled())
        
        for val in [self.usr.el['button apply'],self.usr.el['button cancel']]:
            self.step.genInfo("Verify the '%s' button is disabled." % val)
            assert_false(self.usr.be.button(ui_name=val).is_enabled())
        
        #Active Sessions table
        self.step.genStep("Verify '%s' table header is correct." % self.usr.el['text active_sessions'])
        expect_as_tb_header = [self.usr.el['table as_user_name'],self.usr.el['table as_line'],self.usr.el['table as_from'],self.usr.el['table as_login_time'],self.usr.el['table as_idle_time']]
        as_tb_header = self.usr.tb.header
        self.step.genInfo("Expect data: %s, actual data: %s." % (expect_as_tb_header,as_tb_header))
        assert_equal(expect_as_tb_header,as_tb_header)
        
        self.step.genStep("Verify the '%s' table can not be modified." % self.usr.el['text active_sessions'])
        for col in as_tb_header:
            self.step.genInfo("Verify '%s' column can not be modified." % col)
            assert_false(self.usr.tb.select(row=1,column=col)['editable'])
            
        #User Accounts table
        self.step.genStep("Verify '%s' table header is correct." % self.usr.el['text user_accounts'])
        expect_ua_tb_header = [self.usr.el['table ua_user_name'],self.usr.el['table ua_capability'],self.usr.el['table ua_pwd'],self.usr.el['table ua_confirm_pwd'],self.usr.el['table ua_enabled'],'']
        ua_tb_header = self.usr.ua_tb.header
        self.step.genInfo("Expect data: %s, actual data: %s." % (expect_ua_tb_header,ua_tb_header))
        assert_equal(expect_ua_tb_header,ua_tb_header)
        
        admin_user = self.drive_data["defaultuser"][0]
        monitor_user = self.drive_data["defaultuser"][1]
        self.step.genStep("Verify '%s' and '%s' user is in the '%s' table." % (admin_user,monitor_user,self.usr.el['text user_accounts']))
        expect_data = [[admin_user,admin_user,True],[monitor_user,monitor_user,True]]
        tb_data = self.usr.ua_tb.data(columns=[self.usr.el['table ua_user_name'],self.usr.el['table ua_capability'],self.usr.el['table ua_enabled']])
        for entry in expect_data:
            assert_true(entry in tb_data)
        
        self.__verifyUsers(username=admin_user,editable_cols=[self.usr.el['table ua_pwd'],self.usr.el['table ua_confirm_pwd']],uneditable_cols=[self.usr.el['table ua_user_name'],self.usr.el['table ua_capability'],self.usr.el['table ua_enabled']])
        self.__verifyUsers(username=monitor_user,editable_cols=[self.usr.el['table ua_pwd'],self.usr.el['table ua_confirm_pwd'],self.usr.el['table ua_enabled']],uneditable_cols=[self.usr.el['table ua_user_name'],self.usr.el['table ua_capability']])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
