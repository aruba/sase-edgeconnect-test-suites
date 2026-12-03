import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_edit_validation
]
class TestUsersTabEditValidation(unittest.TestCase):
    """
    Validations for Users tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = UsersTab()
        self.report.vel = self.report.be.el['vxoa_admin_users']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_UsersTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)

        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep("Click '%s' button to add a new user." % self.report.vel['button def_add'])
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(1)
        
        self.step.genStep("Input user name more than 65 characters.")
        self.report.vtb.set(value={self.report.vel['table ua_user_name']:genRandomChar("alphabet",65)})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text username_max_len_msg'])
        
        self.step.genStep("Clear the user name field.")
        self.report.vtb.set(value={self.report.vel['table ua_user_name']:''})
        self.report.vtb.set(value={self.report.vel['table ua_user_name']:'\ue003'})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text username_empty_msg'])
        
        self.step.genStep("Set user name as special characters.")
        self.report.vtb.set(value={self.report.vel['table ua_user_name']:genRandomChar("spec_char",5)})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text username_spec_char_msg'])
        
        self.step.genStep("Set user name as hidden user names - %s." % self.drive_data["hidden_username"])
        for usr in self.drive_data["hidden_username"]:
            self.report.vtb.set(value={self.report.vel['table ua_user_name']:usr})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text hidden_username_msg'])
        
        self.step.genStep("Add a existed user name.")
        self.report.vtb.set(value={self.report.vel['table ua_user_name']:self.drive_data["defaultuser"][0]})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text existed_username_msg'])
        
        self.step.genStep("Set password and confirm password as different character.")
        self.report.vtb.set(value=[genRandomChar("alphabet",5),None,genRandomChar("alphabet",5),genRandomChar("alphabet",6)])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text pwd_not_confirm_msg'])
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
