import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_users,
    pytest.mark.test_template_user_change_default_user_pwd,
    pytest.mark.skip()
]
class TestTemplateUsersChangeDefaultUserPwd(unittest.TestCase):
    """
    Verify the admin's and monitor's password can be changed via Users Template
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.gms_window = Sel().getCurrentWindow()
        menu = MenuGms()
        menu.open(menu.el["link tabs"],menu.el["checkbox tabs_cfg_templates"])
        self.tg = TemplateGroupsGms()
        self.tg_el = self.tg.be.el["gms_templates"]
        self.el = self.tg.be.el["gms_templates_users"]
        self.tg.tb(index=self.el['table user_name'])
        
        self.ap_window = Sel().openNewWindow()
        Sel().switchWindow(self.ap_window)
        self.app = ApMgmGlobals.getAppliance()
        self.login_ap = LoginAp(self.app)
        self.test_app = "%s (%s)" % (self.app["mgmt_addr"],self.app["name"].upper())
        self.login_ap.login()
        self.logout_ap = LogoutAp()
        self.logout_ap.logout()
        
        self.other_ap_window = Sel().openNewWindow()
        Sel().switchWindow(self.other_ap_window)
        self.other_app = ApMgmGlobals.getOtherAppliance()
        self.login_other_ap = LoginAp(self.other_app)
        self.test_other_app = "%s (%s)" % (self.other_app["mgmt_addr"],self.other_app["name"].upper())
        self.login_other_ap.login()
        self.logout_ap.logout()
        
        self.ap_mgmt_sess = ApplianceSession(self.app)
        self.otherap_mgmt_sess = ApplianceSession(self.other_app)
        
    def __config(self,profiles):
        Sel().switchWindow(self.gms_window)
        self.step.genStep("Change settings.")
        for user,pwd in list(profiles.items()):
            self.step.genInfo("Set %s's password as '%s'." % (user,pwd))
            self.tg.tb.set(row=user,value={self.el['table pwd']:pwd,self.el['table confirm_pwd']:pwd})
        time.sleep(2)
        self.tg.be.button(ui_name = self.tg_el['button save'],section=self.tg.be.icon(attr=self.tg_el['icon temp_control_panel'],comment='Control Panel')).click(2)
        
        self.step.genStep("Apply the template %s" % self.temp)
        self.tg.be.button(ui_name=self.tg_el['button apply_templates']).click(1)
        self.tg.be.button(ui_name=self.tg_el['button apply']).click(1)
        assert_equal(self.el['text apply_msg'], self.tg.getApplyStatus()[self.test_app][self.temp])
        assert_equal(self.el['text apply_msg'], self.tg.getApplyStatus()[self.test_other_app][self.temp])
        self.tg.be.button(ui_name=self.tg_el['button close']).click(1)
        
    def __verify(self, app_window, profiles):
        Sel().switchWindow(app_window)
        self.step.genStep("Verify the settings take effect.")
        for user,pwd in list(profiles.items()):
            self.step.genInfo("Login appliance via '%s' user with password '%s'" % (user, pwd))
            assert_true(self.login_ap.login(user,pwd))
            self.logout_ap.logout()

    def test_templateUsersChangeDefaultUserPwd(self):
        Sel().switchWindow(self.gms_window)
        self.step.genStep("Select all appliances.")
        DynaTreeGms().select(self.tg.be.el['gms_tree']['link tree_root'])
        
        self.temp = self.tg_el["link tn_users"]
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.step.genStep("Switch to '%s' template" % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.admin_user = self.drive_data["defaultuser"][0]
        self.monitor_user = self.drive_data["defaultuser"][1]
        self.__config({self.admin_user:self.drive_data['temp_pwd'][0]})
        self.__verify(self.ap_window, {self.admin_user:self.drive_data['temp_pwd'][0],self.monitor_user:self.monitor_user})
        self.__verify(self.other_ap_window, {self.admin_user:self.drive_data['temp_pwd'][0],self.monitor_user:self.monitor_user})
        
        self.__config({self.monitor_user:self.drive_data['temp_pwd'][0]})
        self.__verify(self.ap_window, {self.admin_user:self.drive_data['temp_pwd'][0],self.monitor_user:self.drive_data['temp_pwd'][0]})
        self.__verify(self.other_ap_window, {self.admin_user:self.drive_data['temp_pwd'][0],self.monitor_user:self.drive_data['temp_pwd'][0]})

        self.__config({self.admin_user:self.drive_data['temp_pwd'][1],self.monitor_user:self.drive_data['temp_pwd'][1]})
        self.__verify(self.ap_window, {self.admin_user:self.drive_data['temp_pwd'][1],self.monitor_user:self.drive_data['temp_pwd'][1]})
        self.__verify(self.other_ap_window, {self.admin_user:self.drive_data['temp_pwd'][1],self.monitor_user:self.drive_data['temp_pwd'][1]})
    
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            self.tg.delTempGroup()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            resetAppPwd(self.ap_mgmt_sess)
            self.ap_mgmt_sess.close()
            resetAppPwd(self.otherap_mgmt_sess)
            self.otherap_mgmt_sess.close()
            Sel().quit()
