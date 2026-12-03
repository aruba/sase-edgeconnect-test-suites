import pytest
import lab_credentials
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.usermanagement,
    pytest.mark.test_admin_um_users_capability
]
class TestAdminUsersCapability(unittest.TestCase):
    """
    Verify user's capability work properly
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.login = Login()
        self.logout = Logout()
        assert_true(self.login.login())
        self.usr = AdminUMUsers()
        
    def __save(self,capablilty):
        time.sleep(1)
        self.step.genStep("Save settings.")
        self.usr.be.button(ui_name=self.usr.el['button apply']).click(1)
        self.usr.be.wait(10).until(self.usr.be.ec.invisibility_of_element_located(self.usr.be.icon(attr=self.usr.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        if capablilty == 'admin':
            assert_true(self.usr.be.text(ui_name=self.usr.el['text save_msg']).is_displayed())
        else:
            assert_true(self.usr.be.text(ui_name=self.usr.be.el['common_element']['text no_permission']).is_displayed())
        
    def test_adminUsersCapability(self):
        username = genRandomChar("alphabet",8)
        second_name = genRandomChar("alphabet",8)
        user_pwd = lab_credentials.get('test_user_password_prefix')+genRandomChar("alphabet",4)
        user_profile = [username,'admin',user_pwd,user_pwd,True]
        second_profile =[second_name,'monitor',user_pwd,user_pwd,True]
        
        self.step.genStep("Add a new user(%s) and set '%s' as 'admin'." % (username,self.usr.el['table ua_capability']))
        self.usr.be.button(ui_name=self.usr.el['button def_add']).click(1)
        self.usr.ua_tb.set(value=user_profile)
        self.__save('admin')
        
        self.step.genStep("Login VXOA via '%s' user." % username)
        self.logout.logout()
        self.login.login(username,user_pwd)
        
        self.step.genStep("Verify the new user can be set as 'monitor'.")
        self.usr.menu.select()
        self.usr.ua_tb.set(row=username, value={self.usr.el['table ua_capability']:'monitor'})
        self.__save('admin')
        
        self.step.genStep("Login VXOA via '%s' user." % username)
        self.logout.logout()
        self.login.login(username,user_pwd)
        
        self.step.genStep("Verify the new user can not change settings.")
        self.usr.menu.select()
        self.usr.be.button(ui_name=self.usr.el['button def_add']).click(1)
        self.usr.ua_tb.set(value=second_profile)
        self.__save('monitor')
        self.logout.logout()
        
    def tearDown(self):
        try:
            self.login.login()
            self.usr.menu.select()
            self.usr.ua_tb.delete()
            self.__save('admin')
            self.logout.logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
