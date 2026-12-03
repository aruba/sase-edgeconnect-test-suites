import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_add_edit_del_rule
]
class TestNatPolicyAddEditDelRule(unittest.TestCase):
    """
    sel-762:Verify new rule can be added, updated, and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.nat = Nat()
        self.natel = dict(list(self.nat.el.items())+list(self.nat.ens.items()))
    
    def test_natpolicy_add_edit_del_rule(self):
        ########### Add rules #############
        self.step.genStep('Click icon of "Advanced Setings".')
        time.sleep(30)
        apply_sec = self.nat.be.icon(attr=self.natel['icon ctn_apply']).xpath
        ctn_sec = self.nat.be.icon(attr=self.natel['icon ctn_sec']).xpath
        map_btns_sec = self.nat.be.icon(attr=self.natel['icon map_btns']).xpath
        self.nat.be.icon(attr=self.natel['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "%s".' % self.natel['button add_rule'])
        total_rule_el = self.nat.be.icon(attr=self.natel['icon total_entry'], section=ctn_sec)
        org_num = int(total_rule_el.text)
        org_rules = self.nat.tb.data([self.natel['table priority'], ''], False)
        btn_add_rule = self.nat.be.button(ui_name=self.natel['button add_rule'], section=ctn_sec)
        btn_add_rule.click(0.5)
        
        self.step.genStep('Verify "Total Entries:" is increased by 1.')
        now_num = int(total_rule_el.text)
        assert_equal(org_num+1, now_num)
        
        self.step.genStep('Verify a new rule is added into the map.')
        def_rule = self.nat.getDefRulesFromRest()[0]
        def_rule.pop(0)
        if def_rule[0] == 'Protocol ip':
            def_rule[0] = 'Match Everything'
        org_rules.append(def_rule)
        now_rules = self.nat.tb.data([self.natel['table priority'], ''], False)
        assert_true(assertRecordsEqual(org_rules, now_rules))
        map_slt = self.nat.be.select(comment='Map Selector.', section=map_btns_sec)
        cur_name = map_slt.value
        cur_num = len(self.nat.getMapsDataFromRest()[cur_name])
        
        self.step.genStep('Apply it, verify apply is success and button status is right in this progress.')
        self.nat.applyAndVerifyMsg()
        
        self.step.genStep('Verify this rule is added through check rest url.')
        cur_new_num = len(self.nat.getMapsDataFromRest()[cur_name])
        assert_equal(cur_num+1, cur_new_num)
        
        map2 = genRandomChar('alphabet', 7)
        self.step.genStep('Add a new map "%s".' % map2)
        btn_add_map = self.nat.be.button(ui_name=self.natel['button add_map'], section=map_btns_sec)
        btn_add_map.click(0.5)
        create_sec = self.nat.be.icon(attr=self.natel['icon create_map_sec']).xpath
        self.nat.be.inputbox(ui_name=self.natel['inputbox map_name'], section=create_sec).set(map2)
        self.nat.be.button(ui_name=self.natel['button add'], section=create_sec).click(0.5)
        
        self.step.genStep('Click button "%s".' % self.natel['button add_rule'])
        org_num = now_num
        org_rules = self.nat.tb.data('', False)
        btn_add_rule.click(0.5)
        
        self.step.genStep('Verify "Total Entries:" is increased by 1.')
        now_num = int(total_rule_el.text)
        assert_equal(org_num+1, now_num)
        
        self.step.genStep('Verify a new rule is added into the map.')
        rule2_pri = str(random.choice([random.randint(1, 39999), random.randint(50001,65534)]))
        self.nat.tb.set(value={self.natel['table priority']:rule2_pri})
        rule2 = [rule2_pri] + def_rule
        org_rules.append(rule2)
        now_rules = self.nat.tb.data('', False)
        assert_true(assertRecordsEqual(org_rules, now_rules))
        
        self.step.genStep('Apply it, verify apply is success and button status is right in this progress.')
        self.nat.applyAndVerifyMsg()
        
        self.step.genStep('Verify this rule is added through check rest url.')
        rule2.pop(1)
        map2_dt = self.nat.getMapsDataFromRest()[map2]
        [x.pop(1) for x in map2_dt]
        assert_true(rule2 in map2_dt)
        
        ########### Edit rules #############
        self.step.genStep('Edit rule "%s" randomly.' % rule2_pri)
        test_data = {self.natel['table cmn_match_criteria']:'Protocol egp'}
        test_data.update({self.natel['table nat_type']:self.drive_data['nat_type'][1]})
        test_data.update({self.natel['table nat_direction']:random.choice(self.drive_data['nat_direction'][0:2])})
        test_data.update({self.natel['table nat_ip']:random.choice(self.nat.be.select(comment='NAT IP', section=self.nat.tb.select(rule2_pri, self.natel['table nat_ip'])['loc']).options)})
        test_data.update({self.natel['table fallback']:random.choice([True, False])})
        test_data.update({self.natel['table comment']:genRandomChar('alphabet')})
        self.nat.tb.set(value=test_data)
        
        self.step.genStep('Apply it, verify apply is success and button status is right in this progress.')
        self.nat.applyAndVerifyMsg()
        
        self.step.genStep('Verify the rule "%s" is updated through checking web UI.' % rule2_pri)
        exp_rules = org_rules
        exp_rules[-1][1] = test_data[self.natel['table cmn_match_criteria']]
        exp_rules[-1][2] = test_data[self.natel['table nat_type']]
        exp_rules[-1][3] = test_data[self.natel['table nat_direction']]
        exp_rules[-1][4] = test_data[self.natel['table nat_ip']]
        exp_rules[-1][5] = test_data[self.natel['table fallback']]
        exp_rules[-1].append(test_data[self.natel['table comment']])
        now_rules = self.nat.tb.data('', False)
        assert_true(assertRecordsEqual(exp_rules, now_rules))
        
        self.step.genStep('Verify the rule "%s" is updated through checking Rest.' % rule2_pri)
        map2_dt = self.nat.getMapsDataFromRest()[map2]
        [x.pop(1) for x in map2_dt]
        [x.pop(1) for x in exp_rules]
        assert_true(assertRecordsEqual(exp_rules, map2_dt))

        ########### Delete rules #############
        for map_name in [cur_name, map2]:
            self.step.genStep('Switch to map "%s".' % map_name)
            map_slt.set(map_name)
            self.step.genStep('Delete the rule added in map %s.' % map_name)
            self.nat.tb.delete()
            self.step.genStep('Apply it, verify apply is success and button status is right in this progress.')
            self.nat.applyAndVerifyMsg()
            time.sleep(6)
            self.step.genStep('Verify the rule is deleted through checking web UI.')
            assert_equal([['65535']], self.nat.tb.data(self.natel['table priority']))
            self.step.genStep('Verify the rule is deleted through checking rest url.')
            assert_equal(['65535'], [x[0] for x in self.nat.getMapsDataFromRest()[map_name]])
        self.step.genStep('Verify the total number of rules is right.')
        assert_equal('0', total_rule_el.text)
        
        self.step.genStep('Delete map "%s".' % map2)
        self.nat.be.button(ui_name=self.natel['button del_map'], section=map_btns_sec).click(0.5)
        self.nat.be.button(ui_name=self.natel['button delete'], section=self.nat.be.icon(attr=self.natel['icon del_map_sec']).xpath).click(0.5)
        self.nat.applyAndVerifyMsg()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Disable NAT policy.')
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            disableNATPolicy(spsession, '10')
            spsession.close()
            Sel().quit()  
    
