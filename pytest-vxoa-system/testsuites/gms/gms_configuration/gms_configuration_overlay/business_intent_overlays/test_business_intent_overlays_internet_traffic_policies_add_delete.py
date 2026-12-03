import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_internet_traffic_policies_add_delete
]
class TestBusinessIntentOverlaysInternetTrafficPoliciesAddDelete(unittest.TestCase):
    """
    GMS-10542 [GMS-Business Intent Overlays]The add and delete button work well in  Policies dialog
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.gms_menu = MenuGms()
        self.report = BusinessIntentOverlaysTabGms()
        self.ao = ApplyOverlaysGms()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
          
    def test_businessIntentOverlaysInternetTrafficPoliciesAddDelete(self):
        self.step.genStep('Delete the all exist overlays.')
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)

        self.step.genStep('Create a new overlays.')
        self.step.genStep('Set "Match Traffic".')
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_lan_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_lan_list = overlays_lan_list_1.split('\n')
        match_traffic_value = random.choice(overlays_lan_list)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).set(match_traffic_value)

        self.step.genStep('Set "Topology" and "Traffic Access Policy".')
        self.report.be.text(ui_name=self.report.el['text def_mesh'], section=self.report.el['text def_topology']).click()

        self.step.genStep("Select one value for the 'Primary'")
        self.report.be.checkbox(ui_name=self.drive_data["wan_labels"][0], section=self.report.el['text def_primary']).set(True)

        self.step.genStep('Click the Policies dialog')
        self.report.be.icon(attr=self.report.el['icon policies_icon'], section=self.report.el['text def_policies']).click(30)

        self.step.genStep("Input a value for table 'Service Name', Click the button  'Add' and 'Save'.")
        s_name = genRandomChar(str_type = "alphabet",length=5)
        self.report.be.inputbox(ui_name=self.report.el['inputbox service_name'], ignore_hidden=True, section=self.report.el['text services']).set(s_name)
        self.report.be.button(ui_name=self.report.el['button add'], section=self.report.el['text services']).click(5)
        self.report.be.button(ui_name=self.report.el['button save']).click(1)
        self.report.waitWaitingDialogInvisiable(10)

        self.step.genStep("Verify 'Send to xxx' has been added in Business Intent Overlays page.")
        send_to_sname = 'Send to ' + s_name
        assert_true(self.report.be.text(ui_name=send_to_sname, ignore_hidden=True, section=self.report.el['text def_policies']).is_displayed())
        self.report.be.action_chains.drag_and_drop(self.report.be.text(ui_name=send_to_sname, section=self.report.be.icon(attr=self.report.el['icon policylistavail'],ignore_hidden=True).xpath).loc,self.report.be.icon(attr=self.report.el['icon policylistconfig'],ignore_hidden=True).loc).perform()
        time.sleep(30)

        self.step.genStep("Click the 'save as' button")
        self.report.be.button(ui_name=self.report.el['button def_save_as'], section=self.report.el['text def_title']).click()
        olname = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text save_overlay_title']).set(olname)
        self.report.be.button(ui_name=self.report.el['button save'], section=self.report.el['text save_overlay_title']).click()
        msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
        self.report.be.wait(10).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text message_save_as_succ']))

        self.step.genStep('Apply the overlay to all appliances')
        tree = DynaTreeGms()
        tree.select(tree.el['link tree_root'])
        self.gms_menu.open(self.ao.menu_nav[0], self.ao.menu_nav[1])
        self.ao.be.checkbox(ui_name=olname,section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).set(True)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).click(1)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.el['text sub_title']).click(1)
        assert_true(LogoutGms().logout())

        self.step.genStep("Go to Appliance-Tunnels-PassThrough")
        assert_true(LoginAp().login())
        self.tul = ConfTunnelsAp()
        self.tul.be.button(ui_name=self.tul.el['button def_pt']).click(1)
        self.tul.be.button(ui_name=self.tul.el['button def_add_tunnel']).click(1)

        self.tul.tb.select(column=self.tul.el['table pt_peer_service'],row=1,click=1)
        tul_value = self.tul.be.icon(attr=self.tul.el['icon peer_service_values']).text

        self.step.genStep("Verify the value of Peer/Service equals to the service name in overlay page")
        assert_true(s_name in tul_value)
        assert_true(LogoutAp().logout())

        self.step.genStep("click the 'x'  to delete the testing data.")
        assert_true(LoginGms().login())
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)
        self.report.be.icon(attr=self.report.el['icon policies_icon'], section=self.report.el['text def_policies']).click(30)
        self.report.tb.delete()
        self.report.be.button(ui_name=self.report.el['button save']).click(1)
        self.report.waitWaitingDialogInvisiable(10)

    def tearDown(self):
        try:
            #self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text def_internet_traffic']).click(5)
            self.step.genStep('Delete the all exist overlays.')
            self.gmsrest = GmsRest()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep("Restore tunnel on appliances.")
            resetTunnel(self.spsessions, self.sps)
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
