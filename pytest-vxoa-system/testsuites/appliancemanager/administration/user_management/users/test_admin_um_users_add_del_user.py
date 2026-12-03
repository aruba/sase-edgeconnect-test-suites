import pytest
import lab_credentials
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.usermanagement,
    pytest.mark.test_admin_um_users_add_del_user
]
class TestAdminUsersAddDelUser(unittest.TestCase):
    """
    Add/Delete user in 'Administration - Users' page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.login = Login()
        self.logout = Logout()
        assert_true(self.login.login())
        self.usr = AdminUMUsers()
        
    def __verifyButtonStatus(self,expect_status):
        self.step.genStep("Verify the status of buttons are correct.")
        time.sleep(1)
        for btn,status in list(expect_status.items()):
            self.step.genInfo("Verify the '%s' button is %s." % (btn,"enabled" if status else "disabled"))
            assert_equal(self.usr.be.button(ui_name=btn).is_enabled(),status)
    
    def __verifyUsers(self,username,editable_cols,uneditable_cols):
        self.step.genStep("Verify that the columns '%s' of '%s' user can be modified." % (editable_cols,username))
        for col in editable_cols:
            self.step.genInfo("Verify '%s' of '%s' user can be modified." % (col,username))
            assert_true(self.usr.ua_tb.select(row=username,column=col)['editable'])
            
        self.step.genStep("Verify that the columns '%s' of '%s' user can not be modified." % (uneditable_cols,username))
        for col in uneditable_cols:
            self.step.genInfo("Verify '%s' of '%s' user can not be modified." % (col,username))
            assert_false(self.usr.ua_tb.select(row=username,column=col)['editable'])
    
    def __save(self):
        self.step.genStep("Save settings.")
        self.usr.be.button(ui_name=self.usr.el['button apply']).click(1)
        self.usr.be.wait(10).until(self.usr.be.ec.invisibility_of_element_located(self.usr.be.icon(attr=self.usr.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.usr.be.text(ui_name=self.usr.el['text save_msg']).is_displayed())
        Sel().refresh()
        time.sleep(3)
        
    def test_adminUsersAddDelUser(self):
        self.step.genStep("Click '%s' button to add a new user." % self.usr.el['button def_add'])
        self.usr.be.button(ui_name=self.usr.el['button def_add']).click(1)
        self.__verifyButtonStatus({self.usr.el['button def_add']:False,self.usr.el['button apply']:False,self.usr.el['button cancel']:True})
        
        self.step.genStep("Input the new user info.")
        username = genRandomChar("alphabet",8)
        user_pwd = lab_credentials.get('test_user_password_prefix')+genRandomChar("alphabet",2)
        user_profile = [username,'admin',user_pwd,user_pwd,True]
        self.usr.ua_tb.set(value=user_profile)
        self.__verifyButtonStatus({self.usr.el['button def_add']:True,self.usr.el['button apply']:True,self.usr.el['button cancel']:True})
        self.__save()
        
        self.step.genStep("Verify the new user(%s) is in the '%s' table." % (username,self.usr.el['text user_accounts']))
        assert_true([username,'admin',True] in self.usr.ua_tb.data(columns=[self.usr.el['table ua_user_name'],self.usr.el['table ua_capability'],self.usr.el['table ua_enabled']]))
        self.__verifyUsers(username=username,editable_cols=[self.usr.el['table ua_capability'],self.usr.el['table ua_pwd'],self.usr.el['table ua_confirm_pwd'],self.usr.el['table ua_enabled']],uneditable_cols=[self.usr.el['table ua_user_name']])
        
        self.step.genStep("Verify the new user(%s) can login VXOA." % username)
        self.logout.logout()
        assert_true(self.login.login(username,user_pwd))
        self.logout.logout()
        
        assert_true(self.login.login('admin','admin'))
        self.usr.menu.select()
        self.step.genStep("Delete the new user(%s)." % username)
        self.usr.ua_tb.delete(row=username)
        self.__verifyButtonStatus({self.usr.el['button def_add']:True,self.usr.el['button apply']:True,self.usr.el['button cancel']:True})
        self.__save()
        assert_true([username] not in self.usr.ua_tb.data(self.usr.el['table ua_user_name']))
        
        self.step.genStep("Verify the new user(%s) can not login VXOA." % username)
        self.logout.logout()
        assert_false(self.login.login(username,user_pwd))
    
    def tearDown(self):
        try:
            self.login.login()
            self.usr.menu.select()
            self.usr.ua_tb.delete()
            self.usr.be.button(ui_name=self.usr.el['button apply']).click(1)
            self.logout.logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)       
        finally:
            Sel().quit()
