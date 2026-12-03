import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRouteOperRulesMaps
]
class TestRouteOperRulesMaps(unittest.TestCase):
    """
    Sele-171: Verify a new map and a new rule can be added, renamed, activated, and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
            
    def test_routeOperRulesMaps(self):
        self.step.genStep('Add a new map.')
        self.route = Route()
        old_num = self.route.getRulesNum()['total']
        map_name = genRandomChar('alphabet', 8)
        self.route.addMap(map_name)
        
        self.step.genStep('Verify the new map is displayed in web page before applying.')
        map_sel = self.route.be.select(comment='Map selector')
        assert_equal(map_sel.value, map_name)
        
        self.step.genStep('Verify the default rule is shown in the new map before applying.')
        assert_equal(self.route.ens['section div_table'], self.route.tb.data()[0][self.route.cols_index[self.route.el['table hdr_prio']]])
        
        self.step.genStep('Verify the number of total entries is right before applying.')
        assert_equal(old_num, self.route.getRulesNum()['total'])
        
        self.step.genStep('Rename the new map.')
        new_map_name2 = genRandomChar('alphabet', 8)
        self.route.renameMap(new_map_name2)
        
        self.step.genStep('The new name is updated in web page before applying.')
        assert_equal(new_map_name2, map_sel.value)
        
        self.step.genStep('Rename the default map which is actived.')
        self.def_map = def_map_name2 = genRandomChar('alphabet', 8)
        active_map_name = self.route.activeMap
        map_sel.set(active_map_name)
        self.route.renameMap(def_map_name2)
        
        self.step.genStep('The name of default map is updated in web page before applying.')
        assert_equal(def_map_name2, map_sel.value)
        
        self.step.genStep('Change the active map to the new map.')
        map_sel.set(new_map_name2)
        self.route.be.checkbox(ui_name=self.route.ens['checkbox active_map']).click()
        
        self.step.genStep('Verify the name of active map is updated in web page before applying.')
        assert_equal(new_map_name2, self.route.activeMap)
        
        self.step.genStep('Add a new rule.')
        self.route.be.button(ui_name=self.route.ens['button add_rule']).click()
        tcp_entry= {self.route.el['table hdr_prio']:'12345', self.route.ens['table cmn_match_criteria']:'Protocol tcp'}
        self.route.tb.set(value=tcp_entry)
        
        self.step.genStep('Verify the new rule has been added in the table before applying.')
        row = self.route.getLineNum(tcp_entry[self.route.el['table hdr_prio']])
        assert_equal(tcp_entry[self.route.el['table hdr_prio']], self.route.tb.data()[row][self.route.cols_index[self.route.el['table hdr_prio']]])
        
        self.step.genStep('Verify the total entries has been updated before applying.')
        total_num = self.route.getRulesNum()['total']
        assert_equal(total_num, old_num + 1)
        
        self.step.genStep('Apply changes.')
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify changes successfully applied.')
        assert_true(self.route.be.text(ui_name=self.route.ens['text apply_success_msg']).is_displayed())
        time.sleep(5)
        
        self.step.genStep('Verify all above operations to rules and maps are successful by REST URL.')
        self.route.saveChanges()
        rest_data = self.route.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        self.step.genInfo('Verify the new map is active.')
        assert_equal(rest_data['Active Map'], new_map_name2)
        self.step.genInfo('Verify the default map has been renamed.')
        assert_true(def_map_name2 in list(rest_data.keys()))
        self.step.genInfo('Verify the default rules in the new map are right.')
        indexs = self.route.cols_index
        real_rule1 = [rest_data[new_map_name2][0][indexs[self.route.el['table hdr_prio']]], rest_data[new_map_name2][0][indexs[self.route.ens['table cmn_match_criteria']]]]
        real_rule2 = [rest_data[new_map_name2][1][indexs[self.route.el['table hdr_prio']]], rest_data[new_map_name2][1][indexs[self.route.ens['table cmn_match_criteria']]]]
        real_rules = [real_rule1, real_rule2]
        expect_rules = [[self.route.ens['section div_table'], 'Match Everything'], [tcp_entry[self.route.el['table hdr_prio']], tcp_entry[self.route.ens['table cmn_match_criteria']]]]
        assert_true(assertRecordsEqual(real_rules, expect_rules))
        
        self.step.genStep('Add another new map--test_map2.')
        old_num = self.route.getRulesNum()['total']
        map2_name = genRandomChar('alphabet', 8)
        self.route.addMap(map2_name)
        
        self.step.genStep('Add two rules to the new map.')
        btn_add = self.route.be.button(ui_name=self.route.ens['button add_rule'])
        btn_add.click()
        btn_add.click()
        
        self.step.genStep('Verify the new operates can be applied and saved successfully.')
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        assert_true(self.route.be.text(ui_name=self.route.ens['text apply_success_msg']).is_displayed())
        time.sleep(5)
        self.route.saveChanges()
        
        self.step.genStep('Verify test_map2 is displayed in web page.')
        assert_equal(map_sel.value, map2_name)
        
        self.step.genStep('Verify three rules is displayed in the map table.')
        assert_equal(3, len(self.route.tb.data()))
        
        self.step.genStep('Verify the number of total entries is updated.')
        assert_equal(old_num + 2, self.route.getRulesNum()['total'])
        
        self.step.genStep('Verify the test_map2 and the two rules also can be found in data got by REST URL.')
        rest_data = self.route.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        assert_equal(3, len(rest_data[map2_name]))
        
        self.step.genStep('Add a new rule to test_map2 but not apply it.')
        map_sel.set(map2_name)
        btn_add.click()
        
        self.step.genStep('Click "Cancel" button.')
        self.route.be.button(ui_name=self.route.ens['button cancel'], section=self.route.ens['button apply']).click()
        
        self.step.genStep('Current map is the active one.')
        assert_equal(new_map_name2, map_sel.value)
        
        self.step.genStep('Verify rules in test_map2 can be restored by "Cancel".')
        map_sel.set(map2_name)
        assert_equal(3, len(self.route.tb.data()))
        
        self.step.genStep('Click "X" icons to delete all the rules in test_map2.')
        self.route.delAllRules()
        
        self.step.genStep('Verify the rules are deleted from table before applying.')
        assert_equal(1, len(self.route.tb.data()))
        
        self.step.genStep('Verify the number of total entries is updated before applying.')
        assert_equal(old_num, self.route.getRulesNum()['total'])
        
        self.step.genStep('Verify "delete rule" operate can be applied and saved successfully.')
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        assert_true(self.route.be.text(ui_name=self.route.ens['text apply_success_msg']).is_displayed())
        time.sleep(5)
        self.route.saveChanges()
        
        self.step.genStep('Verify the two rules are removed from data got by REST URL.')
        rest_data = self.route.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        assert_equal(1, len(rest_data[map2_name]))
        assert_equal(self.route.ens['section div_table'], rest_data[map2_name][0][indexs[self.route.el['table hdr_prio']]])
        
        self.step.genStep('Delete test_map2.')
        self.route.delMap()
        
        self.step.genStep('Verify the map is removed from web page.')
        assert_true(map2_name not in map_sel.options)
        
        self.step.genStep('Verify "delete map" operate can be applied and saved successfully.')
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        assert_true(self.route.be.text(ui_name=self.route.ens['text apply_success_msg']).is_displayed())
        self.route.saveChanges()
        
        self.step.genStep('Verify test_map2 is removed from data got by REST URL.')
        rest_data = self.route.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        assert_true(map2_name not in list(rest_data.keys()))
        
        self.step.genStep('Switch to active map.')
        map_sel.set(self.route.activeMap)
        
        self.step.genStep('Delete the map.')
        self.route.delMap()
        
        self.step.genStep('Apply it.')
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        
        self.step.genStep('Verify an error message is displayed to notice active map can NOT be deleted.')
        assert_true(self.route.be.text(ui_name=self.route.ens['text active_map_first']).is_displayed())
        
    def tearDown(self):
        try:
            self.route.be.select(comment='Map selector').set(self.def_map)
            self.route.renameMap(self.route.ens['text def_map_name'])
            self.route.be.checkbox(ui_name=self.route.ens['checkbox active_map']).click()
            self.route.be.button(ui_name=self.route.ens['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            self.route.saveChanges()
            self.route.delAllMaps()
            self.route.delAllRules()
            self.route.be.button(ui_name=self.route.ens['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            self.route.saveChanges()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
