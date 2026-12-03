import pytest
from api.common.apmgm_dependency import *
from copy import deepcopy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyCancel
]
class TestOptPolicyCancel(unittest.TestCase):
    """
    Verify the function of button "Cancel" works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.opt = Optimization()
        self.optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        self.opt.restoreMap()
        
    def test_optPolicyCancel(self):
        opt = self.opt
        optel = self.optel
        
        self.step.genStep('Click "Add Map" button to create a new map. Verify Cancel button is enabled.')
        map1 = genRandomChar('alphabet', 8)
        opt.addMap(map1)
        assert_true(self.opt.be.icon(attr=self.optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new map is removed. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_true(map1 not in opt.be.select(ui_name=optel['select select_map']).options)
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Add Map" button to create a new map, click Apply, then create another map. Verify two maps are created.')
        opt.addMap(map1)
        opt.be.button(ui_name=optel['button apply']).click()
        opt.waitWaitingDialogInvisiable()
        map2 = genRandomChar('alphabet', 7)
        opt.addMap(map2)
        assert_true(map1 in opt.be.select(ui_name=optel['select select_map']).options)
        assert_true(map2 in opt.be.select(ui_name=optel['select select_map']).options)
        
        self.step.genStep('Click Cancel button. Verify the second map is removed, first map is still here.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_true(map1 in opt.be.select(ui_name=optel['select select_map']).options)
        assert_true(map2 not in opt.be.select(ui_name=optel['select select_map']).options)
        
        self.step.genStep('Check "Active Map" to activate the new map. Verify "Current Active Map:" is updated. Cancel button is enabled.')
        opt.be.select(ui_name=optel['select select_map']).set(map1)
        opt.be.checkbox(ui_name=optel['checkbox active_map']).set(True)
        assert_equal(opt.be.icon(attr=optel['icon active_map']).text, map1)
        assert_true(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify "Current Active Map:" is restored. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_equal(opt.be.icon(attr=optel['icon active_map']).text, optel['text def_map_name'])
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Rename Map" button to rename the new map. Verify the new map is renamed. Cancel button is enabled.')
        opt.be.select(ui_name=optel['select select_map']).set(map1)
        opt.renameMap(map2)
        assert_true(map1 not in opt.be.select(ui_name=optel['select select_map']).options)
        assert_true(map2 in opt.be.select(ui_name=optel['select select_map']).options)
        assert_true(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new map name is restored. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_true(map1 in opt.be.select(ui_name=optel['select select_map']).options)
        assert_true(map2 not in opt.be.select(ui_name=optel['select select_map']).options)
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Delete Map" button to delete the new map. Verify the new map is deleted. Cancel button is enabled.')
        opt.be.select(ui_name=optel['select select_map']).set(map1)
        opt.delMap()
        assert_true(map1 not in opt.be.select(ui_name=optel['select select_map']).options)
        assert_true(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new map is restored. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_true(map1 in opt.be.select(ui_name=optel['select select_map']).options)
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Add Rule" button. Verify a new rule is generated. Cancel button is enabled.')
        total_rules = opt.getRulesNum()['total']
        opt.be.button(ui_name=optel['button add_rule']).click()
        assert_equal(opt.getRulesNum()['total'], total_rules+1)
        assert_true(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new rule is removed. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_equal(opt.getRulesNum()['total'], total_rules)
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Add Rule" button to create a new rule, click Apply, then click "Add Rule" again.')
        opt.be.button(ui_name=optel['button add_rule']).click()
        opt.be.button(ui_name=optel['button apply']).click()
        opt.waitWaitingDialogInvisiable()
        opt.be.button(ui_name=optel['button add_rule']).click()
        
        self.step.genStep('Verify two rules are created. Cancel button is enabled.')
        assert_equal(opt.getRulesNum()['total'], total_rules+2)
        assert_true(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify second rule is removed, first rule is still here. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_equal(opt.getRulesNum()['total'], total_rules+1)
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Update the new rule. Verify the rule is updated. Cancel button is enabled.')
        orig_data = opt.tb.data([optel['table hdr_prio'], optel['table cmn_match_criteria']])
        chan_data = deepcopy(orig_data)
        for item in chan_data:
            if item[0] != '65535':
                item[1] = "Source IP/Subnet %s.0.0.0/8" % random.randint(1,126)
                opt.tb.set(row=item[0], value={optel['table cmn_match_criteria']:item[1]})
                break
        cur_data = opt.tb.data([optel['table hdr_prio'], optel['table cmn_match_criteria']])
        self.step.genInfo('Act data: %s, exp data: %s' % (cur_data, chan_data))
        assert_true(assertRecordsEqual(cur_data, chan_data))
        assert_true(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify updates to the rule are restored. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        cur_data = opt.tb.data([optel['table hdr_prio'], optel['table cmn_match_criteria']])
        self.step.genInfo('Act data: %s, exp data: %s' % (cur_data, orig_data))
        assert_true(assertRecordsEqual(cur_data, orig_data))
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "X" to delete the new rule. Verify the new rule is deleted. Cancel button is enabled.')
        total_rules = opt.getRulesNum()['total']
        rules_num = len(opt.tb.data()) - 1
        opt.tb.delete()
        assert_equal(opt.getRulesNum()['total'], total_rules - rules_num)
        assert_true(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new rule is restored. Cancel button is disabled.')
        opt.be.icon(attr=optel['icon cancel']).click(2)
        assert_equal(opt.getRulesNum()['total'], total_rules)
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
    def tearDown(self):
        try:
            self.opt.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
