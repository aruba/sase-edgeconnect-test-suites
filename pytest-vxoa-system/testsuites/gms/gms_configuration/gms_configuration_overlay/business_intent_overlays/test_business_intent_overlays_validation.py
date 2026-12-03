import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_validation
]
class TestBusinessIntentOverlaysValidation(unittest.TestCase):
    """
    Verify validation for page "Business Intent Overlays"
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.gms_menu = Menu()
        self.report = BusinessIntentOverlaysTab()
    
    def __validation(self,element,invalid_list,invalid_message):
        for i in range(0,len(invalid_list)):
            self.report.be.button(ui_name=self.report.el['button def_brownout'], section=self.report.el['text def_use_backup_port']).click()
            self.report.be.inputbox(ui_name=element, section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(invalid_list[i])
            self.save_btn.loc.location_once_scrolled_into_view
            self.save_btn.click()
            msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
            self.report.be.wait(3).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, invalid_message[i]))
        self.report.be.inputbox(ui_name=element, section=self.report.el['text def_link_brown_thre']).set("0")
        
    def test_businessIntentOverlaysValidation(self):
        self.step.genStep('Delete the all exist overlays.')
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep('Open the page Business Intent Overlays directly.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)

        self.step.genStep("Add a new overlay name.")
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['text def_overly_name']).click()
        overlay_name = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_name)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click()

        self.step.genStep("Verify 'Must specify the ACL name or LAN Port to match traffic on'")
        time.sleep(3)
        self.report.be.button(ui_name=self.report.el['button def_brownout'], section=self.report.el['text def_use_backup_port']).click()
        lost_ui = random.randint(0,100)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_loss'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(lost_ui)
        time.sleep(3)
        self.save_btn = self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'], ignore_hidden=True)
        self.save_btn.loc.location_once_scrolled_into_view
        self.save_btn.click()
        msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
        self.report.be.wait(3).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text invalid_acl_lan_port']))

        self.step.genStep("Verify must have at least one WAN primary port selected")
        time.sleep(3)
        self.step.genStep('Set "Match Traffic".')
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_lan_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_lan_list = overlays_lan_list_1.split('\n')
        match_traffic_value = random.choice(overlays_lan_list)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).set(match_traffic_value)
        self.step.genStep("Select one value for the 'Shaping Traffic Class'")
        ran_list = self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True).options
        ran_one = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True).set(ran_one)
        time.sleep(10)
        self.save_btn.loc.location_once_scrolled_into_view
        self.save_btn.click()
        """
        self.report.be.button(ui_name=self.report.el['button def_brownout'], section=self.report.el['text def_use_backup_port']).click()
        lost_ui = random.randint(0,100)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_loss'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(lost_ui)
        time.sleep(3)
        self.save_btn.loc.location_once_scrolled_into_view
        self.save_btn.click()
        """
        msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
        self.report.be.wait(3).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text invalid_primary']))
        
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][0], section=self.report.el['text def_primary']).set(True)
        self.step.genStep("Verify the invalid values and the range for Lost")
        element = self.report.el['inputbox def_loss']
        invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),random.randint(101,200)]
        invalid_message = [self.report.el['text invalid_str_message'],self.report.el['text invalid_str_message'],self.report.el['text invalid_lost']]
        self.__validation(element,invalid_list,invalid_message)
        
        self.step.genStep("Verify the invalid values and the range for latency")
        element = self.report.el['inputbox def_latency']
        invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),random.randint(5000,10000)]
        invalid_message = [self.report.el['text invalid_str_message'],self.report.el['text invalid_str_message'],self.report.el['text invalid_latency']]
        self.__validation(element,invalid_list,invalid_message)
        
        self.step.genStep("Verify the invalid values and the range for jitter")
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_latency'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(random.randint(0,4999))
        element = self.report.el['inputbox def_jitter']
        invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),random.randint(5000,10000)]
        invalid_message = [self.report.el['text invalid_str_message'],self.report.el['text invalid_str_message'],self.report.el['text invalid_jitter']]
        self.__validation(element,invalid_list,invalid_message)
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the all exist overlays.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
