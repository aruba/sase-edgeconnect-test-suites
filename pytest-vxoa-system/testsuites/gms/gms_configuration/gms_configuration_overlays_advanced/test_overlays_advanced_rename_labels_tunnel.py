import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms_configuration_overlays_advanced,
    pytest.mark.test_overlays_advanced_rename_labels_tunnel
]
class TestOverlayAdvancedRenameLablesTunnel(unittest.TestCase):
    """
    sel-1006:Rename Labels
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = BusinessIntentOverlaysTab()
        self.ao = ApplyOverlays()
        self.hostnames = [x['hostName'].upper() for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
        self.gmsrest = GmsRest()
        self.menu = Menu()
        self.lb = InterfaceLabels()
        self.wan_list = self.drive_data['wan_labels'][:]
        self.wan_list_d = self.drive_data['wan_labels'][0:3]
        self.lb_json = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        
    def __waitForSync(self):
        self.step.genStep('Wait for appliances synchronization')
        for i in range(10):
            if not [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['state'] != 1]:
                break
            time.sleep(30)
        
    def __configOverlays(self):
        self.step.genStep('Add a new overlay in Business Intent Overlays tab')
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(5)
        self.step.genStep('Add a new overlay in Business Intent Overlays tab')
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['text def_overly_name']).click()
        self.olname = genRandomChar(str_type="alphabet",length=8)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(self.olname)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click(1)
        self.report.waitWaitingDialogInvisiable()
        time.sleep(5)
        self.step.genStep('Configure the new overlay and save')
        self.report.be.select(ui_name=self.report.el['select def_match_traffic']).set('LAN Port')
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic']).set(self.drive_data['lan_labels'][1])
        for wan_label in self.drive_data['wan_labels']:
            self.report.be.checkbox(ui_name=wan_label, section=self.report.be.icon(attr=self.report.el['icon pri_wan_list']).xpath, num=1).set(True)
        save_btn = self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'])
        save_btn.loc.location_once_scrolled_into_view
        save_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        
    def __applyOverlays(self):
        self.step.genStep('Apply the overlay to all appliances')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        self.menu.open(self.ao.menu_nav[0], self.ao.menu_nav[1])
        self.ao.be.checkbox(ui_name=self.olname,section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).set(True)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).click(1)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.el['text sub_title']).click(1)
        self.report.waitWaitingDialogInvisiable()
        
    def __verifyTunnels(self, exp_ul_num):
        self.step.genStep('Verify tunnels on appliances')
        i = 0
        underlay_rest = {}
        underlay_num = {}
        while i < 20:
            self.step.genInfo('Sleep 30s to wait overlays applied')
            time.sleep(30)
            i += 1
            for hn in self.hostnames:
                underlay_rest[hn] = applianceGetByIndex(RestURL.TUNNELS_CONFIG_AND_STATE, hn[-1])
                underlay_num[hn] = len([x for x in list(underlay_rest[hn].values()) if x['gms_marked'] and x['status'] == 'Up - Active'])
                self.step.genInfo('[%s] Underlay number: %s' % (hn, underlay_num[hn]))
            if underlay_num == exp_ul_num:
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
                if hn[-1] == 'D' or ohn[-1] == 'D':
                    exp_child = ['to_' + ohn + '_' + x + '-' + x for x in self.wan_list_d] # No ATT labels in appliance D
                else:
                    exp_child = ['to_' + ohn + '_' + x + '-' + x for x in self.wan_list]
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
    
    def __policies(self,rest_policy):
        for hn in self.hostnames:
            label_rest = applianceGetByIndex(RestURL.INTERFACES_LABELS, hn[-1])
            lan_label = label_rest['lan']
            policy_rest = applianceGetByIndex(rest_policy, hn[-1])
            active_map = policy_rest['options']['activeMap']
            rules = list(policy_rest['data'][active_map]['prio'].keys())
            self.step.genInfo('[%s] Active map rules: %s' % (hn, rules))
            assert_true('20000' in rules)
            
            act_lan_label_id = policy_rest['data'][active_map]['prio']['20000']['match']['0']['vlan']
            act_lan_label = lan_label[act_lan_label_id]
            self.step.genInfo('[%s] LAN label: expected: %s actual: %s' % (hn, self.lan_name_up, act_lan_label))
            assert_equal(self.lan_name_up, act_lan_label)
            
            exp_comment = "%s overlay" % self.olname
            act_comment = policy_rest['data'][active_map]['prio']['20000']['comment']
            self.step.genInfo('[%s] Comment: expected: %s actual: %s' % (hn, exp_comment, act_comment))
            assert_equal(exp_comment, act_comment)
        
    
    def __verifyRoutePolicies(self): 
        self.step.genStep('Verify Route Policies on appliances')
        rest_policy = RestURL.ROUTE_MAPS
        return self.__policies(rest_policy)
        
    def __verifyQoSPolicies(self):
        self.step.genStep('Verify QoS Policies on appliances')
        rest_policy = RestURL.QOS_MAPS
        return self.__policies(rest_policy)
                    
    def __renameLables(self):
        self.step.genStep("Rename a lan label and a wan label in GMS-Interface labels, save and push the label to appliances")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.wan_name_up = genRandomChar('alphabet', 8)
        self.lan_name_up = genRandomChar('alphabet', 8)
        self.wan_name = random.choice(self.drive_data['wan_labels'][:])
        self.lan_name = self.drive_data['lan_labels'][1]
        self.lb.lb_tb.set(row =self.wan_name,value ={self.lb.el['table label']:self.wan_name_up})
        self.lb.lb_tb.set(row =self.lan_name,value ={self.lb.el['table label']:self.lan_name_up})
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon last_close'],ignore_hidden=True).xpath).click(2)
        
        self.wan_list.remove(self.wan_name)
        self.wan_list.append(self.wan_name_up)
        if self.wan_name in self.wan_list_d:
            self.wan_list_d.remove(self.wan_name)
            self.wan_list_d.append(self.wan_name_up)
                          
    def test_OverlayAdvancedRenameLablesTunnel(self):
        self.__waitForSync()
        self.__configOverlays()
        self.__applyOverlays()
        self.__verifyTunnels({'AOL-VXA':11,'AOL-ECVB':11,'AOL-ECVC':11,'AOL-VXD':9})
        self.__renameLables()
        self.__verifyTunnels({'AOL-VXA':11,'AOL-ECVB':11,'AOL-ECVC':11,'AOL-VXD':9})
        self.__verifyOverlayJson()
        self.__verifyRoutePolicies()
        self.__verifyQoSPolicies()
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.lb_json)
            time.sleep(30)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
