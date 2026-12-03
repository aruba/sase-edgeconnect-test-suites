import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_four_policies_two
]
class TestBusinessIntentOverlaysFourPoliciesTwo(unittest.TestCase):
    """
    GMS-10544 [GMS-Business Intent Overlays]Add 2 policies,Verify the order is 'send to 2','send to 1','Break Out Locally','Backhaul Via Overlay'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.sel = Sel()
        self.report = BusinessIntentOverlaysTab()

    def test_businessIntentOverlaysFourPoliciesTwo(self):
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

        self.step.genStep("Create two policies")
        self.report.be.icon(attr=self.report.el['icon policies_icon'], section=self.report.el['text def_policies']).click(30)
        self.report.tb.delete()
        #self.report.be.button(ui_name=self.report.el['button save']).click(1)
        #self.report.waitWaitingDialogInvisiable(10)

        #self.report.be.icon(attr=self.report.el['icon policies_icon'], section=self.report.el['text def_policies']).click(30)
        s_name_1 = genRandomChar(str_type = "alphabet",length=5)
        s_name_2 = genRandomChar(str_type = "alphabet",length=5)
        send_to_sname_1 = 'Send to ' + s_name_1
        send_to_sname_2 = 'Send to ' + s_name_2
        self.report.be.inputbox(ui_name=self.report.el['inputbox service_name'], ignore_hidden=True, section=self.report.el['text services']).set(s_name_1)
        self.report.be.button(ui_name=self.report.el['button add'], section=self.report.el['text services']).click(5)
        self.report.be.inputbox(ui_name=self.report.el['inputbox service_name'], ignore_hidden=True, section=self.report.el['text services']).set(s_name_2)
        self.report.be.button(ui_name=self.report.el['button add'], section=self.report.el['text services']).click(5)

        self.report.be.button(ui_name=self.report.el['button save']).click(1)
        self.report.waitWaitingDialogInvisiable(10)

        self.step.genStep("Internet traffic:Select four policies'")
        self.report.be.action_chains.drag_and_drop(self.report.be.text(ui_name=send_to_sname_1, section=self.report.be.icon(attr=self.report.el['icon policylistavail'],ignore_hidden=True).xpath).loc,self.report.be.icon(attr=self.report.el['icon policylistconfig'],ignore_hidden=True).loc).perform()
        time.sleep(10)
        self.report.be.action_chains.drag_and_drop(self.report.be.text(ui_name=self.report.el['text backhaul_via_overlay'], section=self.report.be.icon(attr=self.report.el['icon policylistavail'],ignore_hidden=True).xpath).loc,self.report.be.icon(attr=self.report.el['icon policylistconfig'],ignore_hidden=True).loc).perform()
        time.sleep(10)
        self.report.be.action_chains.drag_and_drop(self.report.be.text(ui_name=self.report.el['text break_out_locally'], section=self.report.be.icon(attr=self.report.el['icon policylistavail'],ignore_hidden=True).xpath).loc,self.report.be.icon(attr=self.report.el['icon policylistconfig'],ignore_hidden=True).loc).perform()
        time.sleep(10)
        self.report.be.action_chains.drag_and_drop(self.report.be.text(ui_name=send_to_sname_2, section=self.report.be.icon(attr=self.report.el['icon policylistavail'],ignore_hidden=True).xpath).loc,self.report.be.icon(attr=self.report.el['icon policylistconfig'],ignore_hidden=True).loc).perform()
        policylist_ui = []
        policylist_ui.append('backhaul_via_overlay')
        policylist_ui.append('local_breakout')
        policylist_ui.append('service_1')
        policylist_ui.append('service_2')

        self.report.be.text(ui_name=self.report.el['text peer_unavailable_action'], ignore_hidden=True).is_displayed()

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

    def tearDown(self):
        try:
            self.step.genStep('Delete policies testing data.')
            self.report.be.icon(attr=self.report.el['icon policies_icon'], section=self.report.el['text def_policies']).click(30)
            self.report.tb.delete()
            self.report.be.button(ui_name=self.report.el['button save']).click(1)
            self.report.waitWaitingDialogInvisiable(10)

            self.step.genStep('Delete the all exist overlays.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            time.sleep(30)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
