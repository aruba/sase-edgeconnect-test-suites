import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_users,
    pytest.mark.test_template_user_enable_privilege,
    pytest.mark.skip()
]
class TestTemplateUsersEnablePrivilege(unittest.TestCase):
    """
    Enable/Disable CLI user "Enable" privilege
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.menu.open(self.menu.el["link tabs"],self.menu.el["checkbox tabs_cfg_templates"])
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.tg_el = self.tg.be.el["gms_templates"]
        self.el = self.tg.be.el["gms_templates_users"]
        self.ap = ApMgmGlobals().getAppliance()
        self.other_ap = ApMgmGlobals().getOtherAppliance()
        self.all_apps = self.tree.getAppliances()
        self.ap_mgmt_sess = ApplianceSession(self.ap)
        self.otherap_mgmt_sess = ApplianceSession(self.other_ap)
        
    def __config(self,cli_pwd=None):
        self.step.genStep("%s '%s'." % ("Enable" if cli_pwd else "Disable",self.el['checkbox cli_enable']))
        self.tg.be.checkbox(ui_name=self.el['checkbox cli_enable']).set(True if cli_pwd else False)
        if cli_pwd:
            self.step.genStep("In '%s' section, input a valid password(%s)." % (self.el['text en_privilege'],cli_pwd))
            self.tg.be.inputbox(ui_name=self.el['inputbox cli_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.el['icon sec_content'],comment='CLI Section').loc).set(cli_pwd)
            self.tg.be.inputbox(ui_name=self.el['inputbox cli_confirm_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.el['icon sec_content'],comment='CLI Section').loc).set(cli_pwd)
        time.sleep(2)
        self.tg.be.button(ui_name = self.tg_el['button save'],section=self.tg.be.icon(attr=self.tg_el['icon temp_control_panel'],comment='Control Panel')).click(2)
        
        self.step.genStep("Apply the template %s" % self.temp)
        self.tg.be.button(ui_name=self.tg_el['button apply_templates']).click(1)
        self.tg.be.button(ui_name=self.tg_el['button apply']).click(1)
        assert_equal(self.el['text apply_msg'], self.tg.getApplyStatus()[self.all_apps[0]][self.temp])
        assert_equal(self.el['text apply_msg'], self.tg.getApplyStatus()[self.all_apps[1]][self.temp])
        self.tg.be.button(ui_name=self.tg_el['button close']).click(1)
        
    def test_templateUsersEnablePrivilege(self):
        self.step.genStep("Select all appliances.")
        self.tree.select(self.tg.be.el['gms_tree']['link tree_root'])
        
        self.temp = self.tg_el["link tn_users"]
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.step.genStep("Switch to '%s' template" % self.temp)
        self.tg.switchTemplate(self.temp)
        cli_pwd = self.drive_data['temp_pwd'][0]
        self.__config(cli_pwd)
        
        self.step.genStep("Verify that the password is requested when access to 'Enable' privilege.")
        assert_true(self.tg.isEnablePasswordReq(remote_host=self.ap['mgmt_addr'], username=self.ap['login'], passwd=self.ap['password']))
        assert_true(self.tg.isEnablePasswordReq(remote_host=self.other_ap['mgmt_addr'], username=self.other_ap['login'], passwd=self.other_ap['password']))
        
        self.step.genStep("Verify that the password which is set in '%s' template is accepted." % self.menu.el["checkbox tabs_cfg_templates"])
        assert_true(self.tg.isEnablePwdAccepted(remote_host=self.ap['mgmt_addr'], username=self.ap['login'], passwd=self.ap['password'], enable_pwd=cli_pwd))
        assert_true(self.tg.isEnablePwdAccepted(remote_host=self.other_ap['mgmt_addr'], username=self.other_ap['login'], passwd=self.other_ap['password'], enable_pwd=cli_pwd))
        
        self.__config()
        self.step.genStep("Verify that the password is not requested when access to 'Enable' privilege.")
        assert_false(self.tg.isEnablePasswordReq(remote_host=self.ap['mgmt_addr'], username=self.ap['login'], passwd=self.ap['password']))
        assert_false(self.tg.isEnablePasswordReq(remote_host=self.other_ap['mgmt_addr'], username=self.other_ap['login'], passwd=self.other_ap['password']))

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            resetAppPwd(self.ap_mgmt_sess)
            self.ap_mgmt_sess.close()
            resetAppPwd(self.otherap_mgmt_sess)
            self.otherap_mgmt_sess.close()
            Sel().quit()
