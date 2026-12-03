import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_break_out_locally_breakhaul_via_overlay
]
class TestBusinessIntentOverlaysBreakOutLocallyBreakViaOverlay(unittest.TestCase):
    """
    Internet traffic:Select the 'Break Out Locally' and 'breakhaul_via_overlay', select one primary and one backup
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.sel = Sel()
        self.report = BusinessIntentOverlaysTab()

    def test_businessIntentOverlaysBreakOutLocallyBreakViaOverlay(self):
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

        self.step.genStep('Set "Topology".')
        self.report.be.text(ui_name=self.report.el['text def_mesh'], section=self.report.el['text def_topology']).click()

        self.step.genStep("Unselect the 'Primary' and 'backup'")
        for wan_id in inter_wan_list:
            self.report.be.checkbox(ui_name=rest_data_interface["wan"][wan_id]["name"], section=self.report.el['text def_primary']).set(False)
            self.report.be.checkbox(ui_name=rest_data_interface["wan"][wan_id]["name"], section=self.report.el['text def_backup']).set(False)

        self.step.genStep("Select one value for the 'Primary'")
        wan_id_primary = random.choice(inter_wan_list)
        wan_name_primary = rest_data_interface["wan"][wan_id_primary]["name"]
        self.step.genInfo("wan_name  === %s" %wan_name_primary)
        self.report.be.checkbox(ui_name=wan_name_primary, section=self.report.el['text def_primary']).set(True)

        self.step.genStep("Internet traffic:Select the 'Break Out Locally'")
        self.report.be.action_chains.drag_and_drop(self.report.be.text(ui_name=self.report.el['text backhaul_via_overlay'], section=self.report.be.icon(attr=self.report.el['icon policylistavail'],ignore_hidden=True).xpath).loc,self.report.be.icon(attr=self.report.el['icon policylistconfig'],ignore_hidden=True).loc).perform()
        time.sleep(10)
        self.report.be.action_chains.drag_and_drop(self.report.be.text(ui_name=self.report.el['text break_out_locally'], section=self.report.be.icon(attr=self.report.el['icon policylistavail'],ignore_hidden=True).xpath).loc,self.report.be.icon(attr=self.report.el['icon policylistconfig'],ignore_hidden=True).loc).perform()
        policylist_ui = self.drive_data['policylist_rest']
        self.report.be.text(ui_name=self.report.el['text peer_unavailable_action'], ignore_hidden=True).is_displayed()

        self.step.genStep("Internet traffic:Break Out Locally Using These Interfaces, select one primary and one backup")
        it_id_primary = random.choice(inter_wan_list)
        it_name_primary = rest_data_interface["wan"][it_id_primary]["name"]
        self.step.genInfo("it_name_primary  === %s" %it_name_primary)
        self.report.be.checkbox(ui_name=it_name_primary, section=self.report.el['text break_out_primary_backup']).set(True)

        inter_wan_list.remove(it_id_primary)
        self.step.genInfo("inter_wan_list 222 === %s" %inter_wan_list)
        it_id_backup = random.choice(inter_wan_list)
        it_name_backup = rest_data_interface["wan"][it_id_backup]["name"]
        self.step.genInfo("it_name_backup  === %s" %it_name_backup)
        self.report.be.checkbox(ui_name=it_name_backup, section=self.report.el['text break_out_primary_backup'],num=2).set(True)

        self.step.genStep("Click the 'save as' button")
        self.save_as_btn = self.report.be.button(ui_name=self.report.el['button def_save_as'], section=self.report.el['text def_title'])
        self.save_as_btn.loc.location_once_scrolled_into_view
        self.save_as_btn.click(1)
        overlay_name_ui = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text save_overlay_title']).set(overlay_name_ui)
        self.report.be.button(ui_name=self.report.el['button save'], section=self.report.el['text save_overlay_title']).click()
        msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
        self.report.be.wait(10).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text message_save_as_succ']))
        time.sleep(100)

        self.step.genStep("Verify the UI data equals to the rest data")
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        policylist_rest = rest_data[0]['internetPolicy']['policyList']
        self.step.genInfo("policylist_rest === %s" %policylist_rest)
        assert_equal(policylist_rest, policylist_ui)

        it_primary_rest = rest_data[0]["internetPolicy"]["localBreakout"]["primary"][0].strip()
        self.step.genInfo("it_primary_rest === %s" %it_primary_rest)
        assert_equal(it_primary_rest, it_id_primary)

        it_backup_rest = rest_data[0]["internetPolicy"]["localBreakout"]["backup"][0].strip()
        self.step.genInfo("it_backup_rest === %s" %it_backup_rest)
        assert_equal(it_backup_rest, it_id_backup)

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
