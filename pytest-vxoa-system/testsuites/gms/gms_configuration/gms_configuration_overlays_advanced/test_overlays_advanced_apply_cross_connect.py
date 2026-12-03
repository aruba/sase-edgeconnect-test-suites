import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms_configuration_overlays_advanced,
    pytest.mark.test_overlays_advanced_apply_cross_connect
]
class TestOverlaysAdvancedApplyCrossConnect(unittest.TestCase):
    """
    sel-1010:Apply Overlay from Orchestrator - using ACL- Boost License On -1
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = BusinessIntentOverlaysTab()
        self.ao = ApplyOverlays()
        self.tg = TemplateGroups()
        self.hostnames = [x['hostName'].upper() for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
        self.gmsrest = GmsRest()
        self.menu = Menu()
        
    def __configACLs(self):
        self.step.genStep('Add a new ACL and apply')
        self.menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        self.tg.addTempGroup(genRandomChar("alphabet", 8))
        self.tg.switchTemplate(self.tg.el["link tn_acls"])
        self.tg.be.radiobutton(ui_name=self.tg.be.el['gms_template_acls']['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
        time.sleep(10)
        self.tg.be.button(ui_name=self.tg.be.el['gms_template_acls']['button add_rule']).click(3)
        self.tg.tb.set(value = {self.tg.be.el['gms_template_acls']['table hdr_match_criteria']:'Protocol udp'})
        self.tg.applyTemp(self.tg.el["link tn_acls"])
        
    def __configOverlays(self):
        self.step.genStep('Add a new overlay in Business Intent Overlays tab')
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(5)
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['text def_overly_name']).click()
        self.olname = genRandomChar(str_type="alphabet",length=8)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(self.olname)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click(1)
        self.report.waitWaitingDialogInvisiable()
        time.sleep(5)
        self.step.genStep('Configure the new overlay and save')
        # 1.    Overlay Topology - MESH
        # 2.    Overlay Policy
        #   a.  Use ACL for Traffic Policy
        #   b.  4 Primary WAN interfaces
        #   c.  Brownout
        #   d.  Cross Connect - ON
        #   e.  High Availability
        #   f.  Pass Through
        #   g.  2 (real-time)
        #   h.  BOOST - ON
        self.report.be.select(ui_name=self.report.el['select def_match_traffic'], section=self.report.el['text def_match_traffic']).set(self.drive_data['match_traffic'][0])
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).set('NewACL')

        self.report.be.text(ui_name=self.report.el['text def_mesh'], section=self.report.el['text def_topology'],axes="preceding-sibling",ignore_hidden=True).click()

        #   b.  4 Primary WAN interfaces
        for wan_label in self.drive_data['wan_labels']:
            #self.report.be.checkbox(ui_name=wan_label, section=self.report.be.icon(attr=self.report.el['icon pri_wan_list']).xpath, num=1).set(True)
            #self.report.be.checkbox(ui_name=wan_label, section=self.report.be.icon(attr=self.report.el['icon pri_wan_list']).xpath, num=3).set(True)
            self.report.be.checkbox(ui_name=wan_label, section=self.report.el['text def_primary'],num=1).set(True)

        #   c.  Brownout
        self.report.be.button(ui_name=self.report.el['button def_brownout'], section=self.report.el['text def_use_backup_port']).click()

        #d.  Cross Connect - ON
        for wan_label in self.drive_data['wan_labels']:
            self.report.be.checkbox(ui_name=wan_label, section=self.report.el['text def_primary'],num=3).set(True)
        #   e.  High Availability
        self.report.be.text(ui_name=self.report.el['text def_high_availability'], section=self.report.el['text def_route_mat_tra_wan']).click()

        #   f.  Pass Through
        self.step.genStep("Select one value for the 'Peer Unavailable Action'")
        peerUnavailableAction_ui = self.drive_data['peerUnavailableAction'][1]
        ran_id = random.choice([0,1,2,3,4,5])
        peerUnavailableAction_ui = self.drive_data['peerUnavailableAction'][3]
        peerUnavailableAction_ui_id = self.drive_data['peerUnavailableAction_id'][3]
        self.report.be.select(ui_name=self.report.el['select def_peer_unavailable_action'], ignore_hidden=True).set(peerUnavailableAction_ui)
        #   g.  2 (real-time)
        shape_list = self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True).options
        self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True).set(shape_list[1])
        #   h.  BOOST - ON
        save_btn = self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'])
        save_btn.loc.location_once_scrolled_into_view
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_boost_this_traffic'], section=self.report.el['text boost_license'], ignore_hidden=True).set(True)
        save_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        
    def __applyOverlays(self):
        self.step.genStep('Apply the overlay to all appliances')
        self.menu.open(self.ao.menu_nav[0], self.ao.menu_nav[1])
        self.ao.be.checkbox(ui_name=self.olname,section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).set(True)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).click(1)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.el['text sub_title']).click(1)
        self.report.waitWaitingDialogInvisiable()
        
    def __verifyTunnels(self):
        self.step.genStep('Verify tunnels on appliances')
        i = 0
        underlay_rest = {}
        underlay_num = {}
        while i < 20:
            self.step.genInfo('Sleep 30s to wait overlays applied')
            time.sleep(30)
            i += 1
            for hn in self.hostnames:
                underlay_rest[hn] = applianceGetByIndex(RestURL.TUNNELS, hn[-1])
                underlay_num[hn] = len([x for x in list(underlay_rest[hn].values()) if x['gms_marked']])
                self.step.genInfo('[%s] Underlay number: %s' % (hn, underlay_num[hn]))
            if underlay_num == {'AOL-VXA':44,'AOL-ECVB':44,'AOL-ECVC':44,'AOL-VXD':36}: # Overlays testbed
            #if not filter(lambda x: x != 16, underlay_num.values()): # Other testbed
                time.sleep(30)
                break
        assert_true(i < 20, 'Underlay tunnels number is incorrect after 10 minutes')
        for hn in self.hostnames:
            other_hn = list(self.hostnames)
            other_hn.remove(hn)
            exp_underlay = []
            act_underlay = []
            overlay_rest = applianceGetByIndex(RestURL.BONDEDTUNNELS_CONFIG, hn[-1])
            for ohn in other_hn:
                exp_child = []
                sub1 = self.drive_data['wan_labels'][0:3] if hn[-1] == 'D' else self.drive_data['wan_labels'][:]
                sub2 = self.drive_data['wan_labels'][0:3] if ohn[-1] == 'D' else self.drive_data['wan_labels'][:]
                for s1 in sub1:
                    for s2 in sub2:
                        exp_child.append('to_' + ohn + '_' + s1 + '-' + s2)
                exp_underlay.extend(exp_child)
                exp_overlay = 'to_' + ohn + '_' + self.olname
                overlay_itm = [x for x in list(overlay_rest.values()) if x['alias'] == exp_overlay]
                assert_equal(1, len(overlay_itm), 'Overlay %s number is incorrect' % exp_overlay)
                self.step.genInfo('[%s] Overlay: expected: %s actual: %s' % (hn, exp_overlay, overlay_itm[0]['alias']))
                act_child = list(overlay_itm[0]['bound_tun'].values())
                self.step.genInfo('[%s] %s child: expected: %s actual: %s' % (hn, exp_overlay, exp_child, act_child))
                assert_equal(sorted(exp_child), sorted(act_child))
            for rest_item in list(underlay_rest[hn].values()):
                if rest_item['gms_marked']:
                    act_underlay.append(rest_item['alias'])
                    fast_fail = rest_item['threshold']['fastfail']
                    self.step.genInfo('[%s] %s fast fail: expected: 1 actual: %s' % (hn, rest_item['alias'], fast_fail))
                    assert_equal(1, fast_fail)
            self.step.genInfo('[%s] Underlay: expected: %s actual: %s' % (hn, exp_underlay, act_underlay))
            assert_equal(sorted(exp_underlay), sorted(act_underlay))
        
    def __verifyRoutePolicies(self):
        self.step.genStep('Verify Route Policies on appliances')
        for hn in self.hostnames:
            policy_rest = applianceGetByIndex(RestURL.ROUTE_MAPS, hn[-1])
            active_map = policy_rest['options']['activeMap']
            rules = list(policy_rest['data'][active_map]['prio'].keys())
            self.step.genInfo('[%s] Active map rules: %s' % (hn, rules))
            assert_true('20000' in rules)
            exp_acl = "NewACL"
            act_acl = policy_rest['data'][active_map]['prio']['20000']['match']['0']['acl']
            self.step.genInfo('[%s] ACL: expected: %s actual: %s' % (hn, exp_acl, act_acl))
            assert_equal(exp_acl, act_acl)
            auto_mod = policy_rest['data'][active_map]['prio']['20000']['set']['0']['auto_mod']
            auto_overlay = policy_rest['data'][active_map]['prio']['20000']['set']['0']['auto_overlay']
            down_action = policy_rest['data'][active_map]['prio']['20000']['set']['0']['down_action']
            assert_equal('overlay', auto_mod)
            assert_equal(1, auto_overlay)
            assert_equal('pass-through', down_action)
            exp_comment = "%s overlay" % self.olname
            act_comment = policy_rest['data'][active_map]['prio']['20000']['comment']
            self.step.genInfo('[%s] Comment: expected: %s actual: %s' % (hn, exp_comment, act_comment))
            assert_equal(exp_comment, act_comment)
        
    def __verifyQoSPolicies(self):
        self.step.genStep('Verify QoS Policies on appliances')
        for hn in self.hostnames:
            policy_rest = applianceGetByIndex(RestURL.QOS_MAPS, hn[-1])
            active_map = policy_rest['options']['activeMap']
            rules = list(policy_rest['data'][active_map]['prio'].keys())
            self.step.genInfo('[%s] Active map rules: %s' % (hn, rules))
            assert_true('20000' in rules)
            exp_acl = "NewACL"
            act_acl = policy_rest['data'][active_map]['prio']['20000']['match']['0']['acl']
            self.step.genInfo('[%s] ACL: expected: %s actual: %s' % (hn, exp_acl, act_acl))
            assert_equal(exp_acl, act_acl)
            exp_tc = 2
            act_tc = policy_rest['data'][active_map]['prio']['20000']['set']['0']['traffic_class']
            self.step.genInfo('[%s] Taffic Class: expected: %s actual: %s' % (hn, exp_tc, act_tc))
            assert_equal(exp_tc, act_tc)
            exp_lan = self.drive_data['wan_dscp'][0]
            act_lan = policy_rest['data'][active_map]['prio']['20000']['set']['0']['lan_qos']
            self.step.genInfo('[%s] LAN QoS: expected: %s actual: %s' % (hn, exp_lan, act_lan))
            assert_equal(exp_lan, act_lan)
            exp_wan = self.drive_data['wan_dscp'][1]
            act_wan = policy_rest['data'][active_map]['prio']['20000']['set']['0']['wan_qos']
            self.step.genInfo('[%s] WAN QoS: expected: %s actual: %s' % (hn, exp_wan, act_wan))
            assert_equal(exp_wan, act_wan)
            exp_comment = "%s overlay" % self.olname
            act_comment = policy_rest['data'][active_map]['prio']['20000']['comment']
            self.step.genInfo('[%s] Comment: expected: %s actual: %s' % (hn, exp_comment, act_comment))
            assert_equal(exp_comment, act_comment)
        
    def __verifySubnetSharing(self):
        self.step.genStep('Verify Subnet Sharing on appliances')
        for hn in self.hostnames:
            rest = applianceGetByIndex(RestURL.SYSTEM, hn[-1])
            exp_subnet = True
            act_subnet = rest['auto_subnet']['self']
            self.step.genInfo('[%s] Subnet Sharing: expected: %s actual: %s' % (hn, exp_subnet, act_subnet))
            assert_equal(exp_subnet, act_subnet)
        
    def __verifyOverlayJson(self):
        self.step.genStep('Verify Overlay Configuration json')
        gms_config_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        for hn in self.hostnames:
            app_json = applianceGetByIndex(RestURL.OVERLAYS_CONFIG, hn[-1])
            self.step.genInfo('[%s] Actual Json: %s' % (hn, app_json))
            i = 0
            while i < 30:
                db_json = selNeConfig(RestURL.OVERLAYS_CONFIG, hn)[0][1]
                if db_json == app_json:
                    break
                time.sleep(10)
                i += 1
            self.step.genInfo('[GMS][%s] DB Json: %s' % (hn, db_json))
            assert_true(i < 30, 'Actual Json is not equal to Db json after 5 mins')
            for key in list(gms_config_json[0].keys()):
                if key not in ['tunnelUsagePolicy','internetPolicy','brownoutThresholds','toStringData']:
                    assert_equal(gms_config_json[0][key], db_json[0][key])
        
    def test_OverlaysAdvancedApplyCrossConnect(self):
        self.__configACLs()
        self.__configOverlays()
        self.__applyOverlays()
        self.__verifyTunnels()
        self.__verifyRoutePolicies()
        self.__verifyQoSPolicies()
        self.__verifySubnetSharing()
        self.__verifyOverlayJson()
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)
            self.menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
            self.tg.tb.delete()
            self.tg.applyTemp(self.tg.el["link tn_acls"])
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
