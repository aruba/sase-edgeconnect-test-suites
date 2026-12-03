import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_save_as
]
class TestBusinessIntentOverlaysSaveAs(unittest.TestCase):
    """
    sel-899:Verify the button 'Save as' can work well on page 'Business Intent Overlays'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.report = BusinessIntentOverlaysTab()
          
    def test_businessIntentOverlaysSaveas(self):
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
        self.report.be.select(ui_name=self.report.el['select def_match_traffic'], section=self.report.el['text def_match_traffic']).set(self.drive_data['match_traffic'][1])
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_lan_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_lan_list = overlays_lan_list_1.split('\n')
        match_traffic_value = random.choice(overlays_lan_list)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).set(match_traffic_value)
        
        self.step.genStep("Unselect the 'Primary' and 'backup'")
        for wan_id in inter_wan_list:
            self.report.be.checkbox(ui_name=rest_data_interface["wan"][wan_id]["name"], section=self.report.el['text def_primary']).set(False)
            self.report.be.checkbox(ui_name=rest_data_interface["wan"][wan_id]["name"], section=self.report.el['text def_backup']).set(False)
        
        self.step.genStep("Select one value for the 'Primary' and 'backup'")
        wan_id_primary = random.choice(inter_wan_list)
        wan_name_primary = rest_data_interface["wan"][wan_id_primary]["name"]
        self.step.genInfo("wan_name  === %s" %wan_name_primary)
        self.report.be.checkbox(ui_name=wan_name_primary, section=self.report.el['text def_primary'],num=1).set(True)
        
        inter_wan_list.remove(wan_id_primary)
        self.step.genInfo("inter_wan_list 222 === %s" %inter_wan_list)
        wan_id_backup = random.choice(inter_wan_list)
        wan_name_backup = rest_data_interface["wan"][wan_id_backup]["name"]
        self.step.genInfo("wan_name_backup  === %s" %wan_name_backup)
        self.report.be.checkbox(ui_name=wan_name_backup, section=self.report.el['text def_backup'],num=2).set(True)
        
        self.step.genStep("Select one value for the 'Topology'")
        mesh_or_hub_list =[self.report.el['text def_mesh'], self.report.el['text def_hub']]
        mesh_or_hub = random.choice(mesh_or_hub_list)
        self.report.be.text(ui_name=mesh_or_hub, section=self.report.el['text def_topology'],axes="preceding-sibling",ignore_hidden=True).click()
        
        if mesh_or_hub == self.report.el['text def_hub']:
            self.report.be.link(ui_name=self.report.el['link def_add'], section=self.report.el['text con_to_hub']).click()
            hub_data = self.report.tb.data()
            self.step.genInfo("hub_data  === %s" %hub_data)
            top_len = len(hub_data)
            for i in (1,top_len):
                self.report.tb.set(row=i, value={self.report.el['table hub']: True})
            self.report.be.button(ui_name=self.report.el['button save'], section=self.report.el['text set_app_as_hub']).click()
            for i in (0,top_len - 1):
                self.report.be.checkbox(ui_name=hub_data[i][1], section=self.report.el['text con_to_hub']).set(True)
                
        """
        self.step.genStep("Select one value for the 'Traffic Access Policy'")
        ran_radiobutton = [self.report.el['radiobutton def_tra_on'], self.report.el['radiobutton def_use_acl_mat_traffi']]
        lan_or_acl = random.choice(ran_radiobutton)
        self.report.be.radiobutton(ui_name=lan_or_acl, section=self.report.el['text tra_acc_poli']).set(True)
        if lan_or_acl == self.report.el['radiobutton def_tra_on']:
            ran_list = self.report.be.select(ui_name=self.report.el['select def_tra_on'], section=self.report.el['text tra_acc_poli']).options
            lan_ui = random.choice(ran_list)
            self.report.be.select(ui_name=self.report.el['select def_tra_on'], section=self.report.el['text tra_acc_poli']).set(lan_ui)
        else:
            self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_use_acl_mat_traffi'], section=self.report.el['text def_or']).click(1)
            self.report.be.inputbox(ui_name=self.report.el['inputbox def_use_acl_traffi'], section=self.report.el['text def_or']).set("")
            overlays_acl_data = self.report.be.icon(attr=self.report.el['icon acl_list']).text
            overlays_acl_list = overlays_acl_data.split('\n')
            acl_ui = random.choice(overlays_acl_list)
            self.report.be.inputbox(ui_name=self.report.el['inputbox def_use_acl_traffi'], section=self.report.el['text tra_acc_poli']).set(acl_ui)
        """
        self.step.genStep("Set the values for 'Brownout Thresholds'")
        self.report.be.button(ui_name=self.report.el['button def_brownout'], section=self.report.el['text def_use_backup_port']).click()
        useBackupOnBrownout_ui = True
        lost_ui = random.randint(0,100)
        latency_ui = random.randint(0,5000)
        jitter_ui =  random.randint(0,5000)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_loss'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(lost_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_latency'], section=self.report.el['text def_link_brown_thre'], axes="following-sibling").set(latency_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_jitter'], section=self.report.el['text def_link_brown_thre'],axes="following-sibling").set(jitter_ui)
        

        #self.step.genStep("Select one value for the 'Cross Connect Providers'")
        #ran_list =[True,False]
        #crossConnect_ui = random.choice(ran_list)
        #self.report.be.checkbox(ui_name=self.report.el['checkbox def_cross_conn_providers'], section=self.report.el['text def_route_mat_tra_wan_1']).set(crossConnect_ui)
        
        self.step.genStep("Select one value for the 'Link Bonding Policy'")
        ran_list =[self.report.el['text def_high_availability'], self.report.el['text def_high_quality'], self.report.el['text def_high_throughput'], self.report.el['text def_high_efficiency']]
        bondingPolicy_ui = random.choice(ran_list)
        self.report.be.text(ui_name=bondingPolicy_ui, section=self.report.el['text def_route_mat_tra_wan']).click()
        
        self.step.genStep("Select one value for the 'Peer Unavailable Action'")
        ran_id = random.choice([0,1,2,3,4,5])
        peerUnavailableAction_ui = self.drive_data['peerUnavailableAction'][ran_id]
        peerUnavailableAction_ui_id = self.drive_data['peerUnavailableAction_id'][ran_id]
        self.report.be.select(ui_name=self.report.el['select def_peer_unavailable_action'], ignore_hidden=True).set(peerUnavailableAction_ui)
        
        self.step.genStep("Select one value for the 'Shaping Traffic Class'")
        ran_list = self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True).options
        ran_one = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True).set(ran_one)
        trafficClass_ui = int(ran_one.split(' ')[0].strip())

        self.step.genStep("Select one value for the 'LAN DSCP'")
        ran_list = self.report.be.select(ui_name=self.report.el['select def_lan_dscp'], ignore_hidden=True).options
        lan_dscp_ui = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_lan_dscp'], ignore_hidden=True).set(lan_dscp_ui)

        self.step.genStep("Select one value for the 'WAN DSCP'")
        ran_list = self.report.be.select(ui_name=self.report.el['select def_wan_dscp'], ignore_hidden=True).options
        wan_dscp_ui = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_wan_dscp'], ignore_hidden=True).set(wan_dscp_ui)

        self.step.genStep("Select one value for the 'Boost License'")
        ran_list =[True,False]
        boostTraffic_ui = random.choice(ran_list)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_boost_this_traffic'], ignore_hidden=True).set(boostTraffic_ui)
        
        
        self.step.genStep("Click the 'save as' button")
        self.report.be.button(ui_name=self.report.el['button def_save_as'], section=self.report.el['text def_title']).click()
        overlay_name_ui = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text save_overlay_title']).set(overlay_name_ui)
        self.report.be.button(ui_name=self.report.el['button save'], section=self.report.el['text save_overlay_title']).click()
        msg_bar_xpath = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment="Global Message").xpath
        self.report.be.wait(10).until(self.report.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.report.el['text message_save_as_succ']))
        
        
        self.step.genStep("Verifty the overlay name has been saved in UI") 
        overlays_name_data = self.report.be.select(ui_name=self.report.el['select overlays']).options
        self.step.genInfo("overlays_name_data === %s" %overlays_name_data)
        assert_true(overlay_name_ui in overlays_name_data)
        
        self.step.genStep("Verify the UI data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        overlay_name_rest = rest_data[0]["name"]
        self.step.genInfo("overlay_name_rest === %s" %overlay_name_rest)
        assert_equal(overlay_name_rest, overlay_name_ui)
        
        primary_rest = rest_data[0]["wanPorts"]["primary"][0].strip()
        self.step.genInfo("primary_rest === %s" %primary_rest)
        assert_equal(primary_rest, wan_id_primary)
        
        backup_rest = rest_data[0]["wanPorts"]["backup"][0].strip()
        self.step.genInfo("backup_rest === %s" %backup_rest)
        assert_equal(backup_rest, wan_id_backup)
        
        mesh_hub_rest = self.drive_data['topology'][rest_data[0]["topology"]["topologyType"]-1] 
        self.step.genInfo("mesh_hub_rest === %s" %mesh_hub_rest)
        assert_equal(mesh_hub_rest, mesh_or_hub)
        
        """
        if lan_or_acl == self.report.el['radiobutton def_tra_on']:
            lan_rest_overlay = rest_data[0]["match"]["interfaceLabel"]
            rest_data_interface = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
            lan_rest = rest_data_interface["lan"][lan_rest_overlay]["name"]
            self.step.genInfo("lan_rest === %s" %lan_rest)
            assert_equal(lan_rest, lan_ui)
        else:
            acl_rest = rest_data[0]["match"]["acl"] 
            self.step.genInfo("acl_rest === %s" %acl_rest)
            assert_equal(acl_rest, acl_ui)
        """
        loss_rest = rest_data[0]["brownoutThresholds"]["loss"]
        self.step.genInfo("loss_rest === %s" %loss_rest)
        assert_equal(loss_rest, lost_ui)
        
        latency_rest = rest_data[0]["brownoutThresholds"]["latency"]
        self.step.genInfo("latency_rest === %s" %latency_rest)
        assert_equal(latency_rest, latency_ui)
        
        jitter_rest = rest_data[0]["brownoutThresholds"]["jitter"]
        self.step.genInfo("jitter_rest === %s" %jitter_rest)
        assert_equal(jitter_rest, jitter_ui)
        
        bondingPolicy_rest = self.drive_data['bondingpolicy'][rest_data[0]["bondingPolicy"]-1]
        self.step.genInfo("bondingPolicy_rest === %s" %bondingPolicy_rest)
        self.step.genInfo("bondingPolicy_ui === %s" %bondingPolicy_ui)
        assert_equal(bondingPolicy_rest, bondingPolicy_ui)
        
        #crossConnect_rest = rest_data[0]["crossConnect"]
        #self.step.genInfo("crossConnect_rest === %s" %crossConnect_rest)
        #assert_equal(crossConnect_rest, crossConnect_ui)
        
        useBackupOnBrownout_rest = rest_data[0]['useBackupOnBrownout']
        self.step.genInfo("useBackupOnBrownout_rest === %s" %useBackupOnBrownout_rest)
        assert_equal(useBackupOnBrownout_rest, useBackupOnBrownout_ui)
        
        trafficClass_rest = int(rest_data[0]['trafficClass'].strip())
        self.step.genInfo("trafficClass_rest === %s" %trafficClass_rest)
        assert_equal(trafficClass_rest, trafficClass_ui)

        lan_dscp_rest = rest_data[0]['lanDscp'].strip()
        self.step.genInfo("lan_dscp_rest === %s" %lan_dscp_rest)
        assert_equal(lan_dscp_rest, lan_dscp_ui)

        wan_dscp_rest = rest_data[0]['wanDscp'].strip()
        self.step.genInfo("wan_dscp_rest === %s" %wan_dscp_rest)
        assert_equal(wan_dscp_rest, wan_dscp_ui)

        boostTraffic_rest = rest_data[0]['boostTraffic']
        self.step.genInfo("boostTraffic_rest === %s" %boostTraffic_rest)
        assert_equal(boostTraffic_rest, boostTraffic_ui)
        
        peerUnavailableAction_rest = rest_data[0]["overlayFallbackOption"]
        self.step.genInfo("peerUnavailableAction_rest === %s" %peerUnavailableAction_rest)
        assert_equal(peerUnavailableAction_rest, peerUnavailableAction_ui_id)
        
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
