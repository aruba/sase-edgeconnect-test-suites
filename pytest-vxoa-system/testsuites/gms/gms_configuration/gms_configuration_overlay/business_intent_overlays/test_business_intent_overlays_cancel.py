import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_cancel
]
class TestBusinessIntentOverlaysCancel(unittest.TestCase):
    """
    Verify the button 'Cancel' can work well on page 'Business Intent Overlays'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.report = BusinessIntentOverlaysTab()
          
    def test_businessIntentOverlaysCancel(self):
        self.step.genStep('Delete the all exist overlays.')
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        rest_data_interface = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.step.genInfo("rest_data_interface  === %s" %rest_data_interface)
        
        inter_wan_list =[]
        for key in list(rest_data_interface['wan'].keys()):
             if rest_data_interface['wan'][key]['active'] == True:
                 inter_wan_list.append(key)
        self.step.genInfo("inter_wan_list  === %s" %inter_wan_list)

        self.step.genStep('Set "Match Traffic".')
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_lan_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_lan_list = overlays_lan_list_1.split('\n')
        match_traffic_value = random.choice(overlays_lan_list)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).set(match_traffic_value)


        self.step.genStep('Set "Topology" and "Traffic Access Policy".')
        self.report.be.text(ui_name=self.report.el['text def_mesh'], section=self.report.el['text def_topology']).click()

        self.step.genStep("Unselect the 'Primary' and 'backup'")
        for wan_id in inter_wan_list:
            self.report.be.checkbox(ui_name=rest_data_interface["wan"][wan_id]["name"], section=self.report.el['text def_primary']).set(False)
            self.report.be.checkbox(ui_name=rest_data_interface["wan"][wan_id]["name"], section=self.report.el['text def_backup']).set(False)

        self.step.genStep("Select one value for the 'Primary' and 'backup'")
        wan_id_primary = random.choice(inter_wan_list)
        wan_name_primary = rest_data_interface["wan"][wan_id_primary]["name"]
        self.step.genInfo("wan_name  === %s" %wan_name_primary)
        self.report.be.checkbox(ui_name=wan_name_primary, section=self.report.el['text def_primary']).set(True)

        inter_wan_list.remove(wan_id_primary)
        self.step.genInfo("inter_wan_list 222 === %s" %inter_wan_list)
        wan_id_backup = random.choice(inter_wan_list)
        wan_name_backup = rest_data_interface["wan"][wan_id_backup]["name"]
        self.step.genInfo("wan_name_backup  === %s" %wan_name_backup)
        self.report.be.checkbox(ui_name=wan_name_backup, section=self.report.el['text def_backup']).set(True)

        self.step.genStep("Set the values for 'Brownout Thresholds'")
        self.report.be.button(ui_name=self.report.el['button def_brownout'], section=self.report.el['text def_use_backup_port']).click()
        lost_ui = random.randint(0,100)
        latency_ui = random.randint(0,5000)
        jitter_ui =  random.randint(0,5000)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_loss'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(lost_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_latency'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(latency_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_jitter'], section=self.report.el['text def_link_brown_thre'],axes="following-sibling").set(jitter_ui)

        self.step.genStep("Click the 'save as' button")
        self.report.be.button(ui_name=self.report.el['button def_save_as'], section=self.report.el['text def_title']).click()
        overlay_name_ui = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text save_overlay_title']).set(overlay_name_ui)
        self.report.be.button(ui_name=self.report.el['button save'], section=self.report.el['text save_overlay_title']).click()
        msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
        self.report.be.wait(10).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text message_save_as_succ']))
        time.sleep(100)
        
        self.step.genStep("Set the values for 'Link Brownout Thresholds'")
        lost_ui_2 = random.randint(0,100)
        latency_ui_2 = random.randint(0,5000)
        jitter_ui_2 =  random.randint(0,5000)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_loss'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(lost_ui_2)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_latency'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(latency_ui_2)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_jitter'], section=self.report.el['text def_link_brown_thre'],axes="following-sibling").set(jitter_ui_2)
        
        time.sleep(30)
        
        self.step.genStep("Click the 'cancel' button")
        self.report.be.button(ui_name=self.report.el['button def_cancel'], section=self.report.el['text def_title'], ignore_hidden=True).click()
        
        time.sleep(100)
        
        self.step.genStep("Verify the UI data don't been updated")
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        chged_rest = [[rd["brownoutThresholds"]["loss"], rd["brownoutThresholds"]["latency"], rd["brownoutThresholds"]["jitter"]] for rd in rest_data if rd['name'] == overlay_name_ui]
        loss_rest = chged_rest[0][0]
        self.step.genInfo("loss_rest === %s" %loss_rest)
        assert_equal(loss_rest, lost_ui)
        
        latency_rest = chged_rest[0][1]
        self.step.genInfo("latency_rest === %s" %latency_rest)
        assert_equal(latency_rest, latency_ui)
        
        jitter_rest = chged_rest[0][2]
        self.step.genInfo("jitter_rest === %s" %jitter_rest)
        assert_equal(jitter_rest, jitter_ui)
        
        self.step.genStep("Verify the data doesn't change in UI")
        lost_ui_3 = self.report.be.inputbox(ui_name=self.report.el['inputbox def_loss'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").value
        latency_ui_3 = self.report.be.inputbox(ui_name=self.report.el['inputbox def_latency'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").value
        jitter_ui_3 = self.report.be.inputbox(ui_name=self.report.el['inputbox def_jitter'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").value
        assert_equal(loss_rest, int(lost_ui_3))
        assert_equal(latency_rest, int(latency_ui_3))
        assert_equal(jitter_rest, int(jitter_ui_3))
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the all exist overlays.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(30)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
