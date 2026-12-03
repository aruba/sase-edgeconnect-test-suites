import pytest
from api.common.apmgm_dependency import *
from copy import deepcopy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyCancel
]
class TestQosPolicyCancel(unittest.TestCase):
    """
    Verify the function of button "Cancel" works well.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.qos = QoS()
        self.qosel = dict(list(self.qos.ens.items())+list(self.qos.el.items()))
        self.qos.restoreMap()
        
    def test_qosPolicyCancel(self):
        qos = self.qos
        qosel = self.qosel
        
        self.step.genStep('Click "Add Map" button to create a new map. Verify Cancel button is enabled.')
        map1 = genRandomChar('alphabet', 8)
        qos.addMap(map1)
        assert_true(self.qos.be.icon(attr=self.qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new map is removed. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_true(map1 not in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Add Map" button to create a new map, click Apply, then create another map. Verify two maps are created.')
        qos.addMap(map1)
        qos.be.button(ui_name=qosel['button apply']).click()
        qos.waitWaitingDialogInvisiable()
        map2 = genRandomChar('alphabet', 7)
        qos.addMap(map2)
        assert_true(map1 in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_true(map2 in qos.be.select(ui_name=qosel['select select_map']).options)
        
        self.step.genStep('Click Cancel button. Verify the second map is removed, first map is still here.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_true(map1 in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_true(map2 not in qos.be.select(ui_name=qosel['select select_map']).options)
        
        self.step.genStep('Check "Active Map" to activate the new map. Verify "Current Active Map:" is updated. Cancel button is enabled.')
        qos.be.select(ui_name=qosel['select select_map']).set(map1)
        qos.be.checkbox(ui_name=qosel['checkbox active_map']).set(True)
        assert_equal(qos.be.icon(attr=qosel['icon active_map']).text, map1)
        assert_true(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify "Current Active Map:" is restored. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_equal(qos.be.icon(attr=qosel['icon active_map']).text, qosel['text def_map_name'])
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Rename Map" button to rename the new map. Verify the new map is renamed. Cancel button is enabled.')
        qos.be.select(ui_name=qosel['select select_map']).set(map1)
        qos.renameMap(map2)
        assert_true(map1 not in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_true(map2 in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_true(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new map name is restored. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_true(map1 in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_true(map2 not in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Delete Map" button to delete the new map. Verify the new map is deleted. Cancel button is enabled.')
        qos.be.select(ui_name=qosel['select select_map']).set(map1)
        qos.delMap()
        assert_true(map1 not in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_true(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new map is restored. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_true(map1 in qos.be.select(ui_name=qosel['select select_map']).options)
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Add Rule" button. Verify a new rule is generated. Cancel button is enabled.')
        total_rules = qos.getRulesNum()['total']
        qos.be.button(ui_name=qosel['button add_rule']).click()
        assert_equal(qos.getRulesNum()['total'], total_rules+1)
        assert_true(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new rule is removed. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_equal(qos.getRulesNum()['total'], total_rules)
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "Add Rule" button to create a new rule, click Apply, then click "Add Rule" again.')
        qos.be.button(ui_name=qosel['button add_rule']).click()
        qos.be.button(ui_name=qosel['button apply']).click()
        qos.waitWaitingDialogInvisiable()
        qos.be.button(ui_name=qosel['button add_rule']).click()
        
        self.step.genStep('Verify two rules are created. Cancel button is enabled.')
        assert_equal(qos.getRulesNum()['total'], total_rules+2)
        assert_true(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify second rule is removed, first rule is still here. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_equal(qos.getRulesNum()['total'], total_rules+1)
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Update the new rule. Verify the rule is updated. Cancel button is enabled.')
        orig_data = qos.tb.data()
        dscp_name = random.randint(0,63)
        qos.tb.set(row=1,value={qosel['table hdr_prio']:str(random.randint(1, 9999)), qosel['table hdr_comment']:genRandomChar("alphabet", 8)})
        qos.tb.set(row=1,value={qosel['table hdr_match_criteria']: 'DSCP %s' % dscp_name,qosel['table hdr_tc']:'',qosel['table hdr_lan']:'',qosel['table hdr_wan']:''})

        assert_true(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        self.step.genStep('Click Cancel button. Verify updates to the rule are restored. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        cur_data = qos.tb.data()
        self.step.genInfo('Act data: %s, exp data: %s' % (cur_data, orig_data))
        assert_true(assertRecordsEqual(cur_data, orig_data))
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click "X" to delete the new rule. Verify the new rule is deleted. Cancel button is enabled.')
        qos.tb.delete()
        assert_equal(qos.getRulesNum()['total'], total_rules)
        assert_true(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Click Cancel button. Verify the new rule is restored. Cancel button is disabled.')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        assert_equal(qos.getRulesNum()['total'], total_rules+1)
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
    def tearDown(self):
        try:
            self.qos.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
