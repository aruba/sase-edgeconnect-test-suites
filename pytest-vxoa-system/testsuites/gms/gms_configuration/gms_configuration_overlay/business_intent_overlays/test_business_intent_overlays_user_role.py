import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_update_user_role,
    pytest.mark.userrole
]
class TestBusinessIntentOverlaysUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Business Intent Overlays
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.gms_menu = Menu()
        self.report = BusinessIntentOverlaysTab()
        self.init_el = self.report.be.el['initialization']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.report.be.el['gms_user_management']['text role_net_mgmt'],self.gms_menu.el['link ga_license_mgmt']))
            self.report.be.text(ui_name=self.report.el['text def_title'], section=self.report.el['text def_title'], ignore_hidden=True).is_displayed()
            self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['text def_overly_name'], axes="following-sibling").click()
            overlay_name = genRandomChar(str_type = "alphabet",length=6)
            self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_name)
            self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click()
            msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
            self.report.be.wait(1).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text message_save_as_succ']))
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.report.be.el['gms_user_management']['text role_net_mon'])
            self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['text def_overly_name']).click()
            overlay_name = genRandomChar(str_type = "alphabet",length=6)
            self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_name)
            self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click()
            msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
            self.report.be.wait(1).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text message_monuser']))
            Logout().logout()
            
    def test_businessIntentOverlaysUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.report.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.report.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            self.report.be.link(ui_name=self.report.el['link def_del_name'], section=self.report.el['text def_overly_name']).click()
            self.report.be.button(ui_name=self.report.el['button delete'], section=self.report.el['text con_overlay_dele']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
