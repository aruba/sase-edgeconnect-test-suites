import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms_configuration_overlays_advanced,
    pytest.mark.test_overlays_advanced_delete_appliance
]
class TestOverlaysAdvancedDeleteAppliance(unittest.TestCase):
    """
    sel-1014:Delete an appliance
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = BusinessIntentOverlaysTab()
        self.ao = ApplyOverlays()
        self.gms_appliances_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.hostnames = [x['hostName'].upper() for x in self.gms_appliances_rest]
        self.appliance_a = ApMgmGlobals.getApplianceByIndex('A')
        app_rest_a = [x for x in self.gms_appliances_rest if x['hostName'].upper() == self.appliance_a['name'].upper()][0]
        self.appliance_new_a = {'groupId':app_rest_a['groupId'],'userName':self.appliance_a['password'],'password':self.appliance_a['password'],'IP':self.appliance_a['mgmt_addr'],'webProtocolType':3,'networkRole':'2'}
        self.gmsrest = GmsRest()
        self.menu = Menu()
        self.tree = DynaTree()
        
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
        self.tree.select(self.tree.el['link tree_root'])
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
                    exp_child = ['to_' + ohn + '_' + x + '-' + x for x in self.drive_data['wan_labels'][0:3]] # No ATT labels in appliance D
                else:
                    exp_child = ['to_' + ohn + '_' + x + '-' + x for x in self.drive_data['wan_labels']]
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
        
    def __deleteAppliance(self):
        self.step.genStep('Delete appliance A')
        appliances = self.tree.getAppliances()
        tree_a = [x for x in appliances if self.appliance_a['name'].upper() in x][0]
        self.tree.disselect(self.tree.el['link tree_root'])
        self.tree.select(tree_a)
        rfo = RemoveFromOrch()
        self.menu.open(rfo.menu_nav[0], rfo.menu_nav[1])
        rfo.be.button(ui_name=rfo.el['button def_delete'], section=rfo.el['text title']).click(10)
        self.hostnames.remove(self.appliance_a['name'].upper())
        
    def test_OverlaysAdvancedDeleteAppliance(self):
        self.__configOverlays()
        self.__applyOverlays()
        self.__verifyTunnels({'AOL-VXA':11,'AOL-ECVB':11,'AOL-ECVC':11,'AOL-VXD':9})
        self.__verifyOverlayJson()
        self.__deleteAppliance()
        self.__verifyTunnels({'AOL-ECVB':7,'AOL-ECVC':7,'AOL-VXD':6})
        self.__verifyOverlayJson()
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(30)
            if len(getGmsRestSession(GmsRestURL.APPLIANCE)) < 4:
                postGmsRestSession(GmsRestURL.APPLIANCE_NEW, self.appliance_new_a)
                for i in range(10):
                    time.sleep(30)
                    if 'AOL-VXA' in [x['hostName'] for x in getGmsRestSession(GmsRestURL.APPLIANCE)]:
                        break
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
