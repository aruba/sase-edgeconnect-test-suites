import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_users,
    pytest.mark.test_template_user_validation
]
class TestTemplateUsersValidation(unittest.TestCase):
    """
    Users template validation test.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el["gms_templates"]
        self.el = self.tg.be.el["gms_templates_users"]
        self.tg.tb(index=self.el['table user_name'])
        
    def __verify(self):
        self.step.genStep("Verify the error mssage is displayed.")
        assert_true(self.tg.be.text(ui_name=self.el['text pwd_unmatch_msg']).is_displayed())
        
        self.step.genStep("Verify the status of button is correct.")
        temp_ctrl_panel = self.tg.be.icon(attr=self.tg_el['icon temp_control_panel']).loc
        self.step.genInfo("Verify the '%s' button is disabled." % self.tg_el['button save'])
        assert_false(self.tg.be.button(ui_name=self.tg_el['button save'],section=temp_ctrl_panel).is_enabled())
        self.step.genInfo("Verify the '%s' button is disabled." % self.tg_el['button saveas'])
        assert_false(self.tg.be.button(ui_name=self.tg_el['button saveas'],section=temp_ctrl_panel).is_enabled())
        self.step.genInfo("Verify the '%s' button is disabled." % self.tg_el['button cancel'])
        assert_true(self.tg.be.button(ui_name=self.tg_el['button cancel'],section=temp_ctrl_panel).is_enabled())
        self.tg.be.button(ui_name=self.tg_el['button cancel'],section=temp_ctrl_panel).click(1)

    def test_TemplateUsersValidation(self):
        self.temp = self.tg_el["link tn_users"]
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.step.genStep("Switch to '%s' template" % self.temp)
        self.tg.switchTemplate(self.temp)
        
        pwd = genRandomChar("alphabet", 5)
        confirm_pwd = genRandomChar("alphabet", 6)
        self.step.genStep("Enable '%s'." % self.el['checkbox cli_enable'])
        self.tg.be.checkbox(ui_name=self.el['checkbox cli_enable']).set(True)
        self.step.genStep("In CLI user 'Enable' privilege section, input a password in '%s' field, and input another password in '%s' field." % (self.el['inputbox cli_pwd'],self.el['inputbox cli_confirm_pwd']))
        self.tg.be.inputbox(ui_name=self.el['inputbox cli_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.el['icon sec_content'],comment='CLI Section').loc).set(pwd)
        self.tg.be.inputbox(ui_name=self.el['inputbox cli_confirm_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.el['icon sec_content'],comment='CLI Section').loc).set(confirm_pwd)
        self.__verify()
        
        admin_user = self.drive_data["defaultuser"][0]
        monitor_user = self.drive_data["defaultuser"][1]
        
        for user in [admin_user,monitor_user]:
            self.step.genStep("In User Accounts table, input a password in %s's 'Password' field, and input another password in %s's 'Confirm Password' field." % (user,user))
            self.tg.tb.set(row=user,value={self.el['table pwd']:pwd,self.el['table confirm_pwd']:confirm_pwd})
            time.sleep(1)
            self.__verify()
            
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
