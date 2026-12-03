import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyOprRules
]
class TestOptPolicyOprRules(unittest.TestCase):
    """
    Verify new rule can be added, updated, and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.opt = Optimization()
        self.optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
    
    def __verifyBtnStat(self, status):
        self.step.genStep("Verify the buttons Apply and Cancel status: %s." % status)
        assert_equal(self.opt.be.button(ui_name=self.optel['button apply']).is_enabled(), status[0])
        assert_equal(self.opt.be.icon(attr=self.optel['icon cancel']).is_enabled(), status[1])
    
    def __applyAndVerifyMsg(self):
        self.__verifyBtnStat([True, True])
        self.step.genStep('Click Apply button.')
        self.opt.be.button(ui_name=self.optel['button apply']).click()
        self.opt.waitWaitingDialogInvisiable()
        self.step.genStep('Verify message "%s" is displayed.' % self.optel['text apply_success_msg'])
        msg_bar = self.opt.be.icon(attr=self.opt.be.el['common_element']['icon global_msg'], comment="Global Message")
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.optel['text apply_success_msg'])
        self.__verifyBtnStat([False, False])
    
    def test_optPolicyOprRules(self):
        opt = self.opt
        optel = self.optel
        
        map1 = genRandomChar('alphabet', 8)
        map2 = genRandomChar('alphabet', 7)
        
        self.step.genStep('Create a new map "%s".' % map1)
        opt.addMap(map1)
        total_rules = opt.getRulesNum()['total']
        self.step.genStep('Click "Add Rule" to create an entry.')
        opt.be.button(ui_name=optel['button add_rule']).click()
        opt.be.button(ui_name=optel['button add_rule']).click()
        self.step.genStep('Verify "Total Entries:" is increased by 2.')
        assert_equal(opt.getRulesNum()['total'], total_rules+2)
        
        first_rule = self.drive_data['first_rule_pri'][0]
        sec_rule = str(int(first_rule) + 10)
        self.step.genStep('Verify the priority of first rule is %s, second rule is %s.' % (first_rule, sec_rule))
        org_def = self.opt.getDefRulesByRest()
        expected_pri = selColumns(org_def, [0])
        expected_pri.append([first_rule])
        expected_pri.append([sec_rule])
        assert_true(assertRecordsEqual(self.opt.tb.data(['Priority']), expected_pri))
        
        self.step.genStep('Create another new map "%s".' % map2)
        opt.addMap(map2)
        total_rules = opt.getRulesNum()['total']
        self.step.genStep('Click "Add Rule" to create an entry.')
        btn_add = opt.be.button(ui_name=optel['button add_rule'])
        btn_add.click()
        map2_data = opt.tb.data([''], False)
        self.step.genStep('Verify "Total Entries:" is increased by 1.')
        assert_equal(opt.getRulesNum()['total'], total_rules+1)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify above changes are saved by Rest URL.')
        rest_data = opt.getMapsDataByRest()
        self.step.genInfo('Map data: %s, rest data: %s' % (map2_data, rest_data[map2]))
        assert_true(assertRecordsEqual(map2_data, rest_data[map2]))
        
        self.step.genStep('Update the new rule in map "%s".' % map2)
        self.step.genInfo('Generate some data.')
        hdrs = [optel['table hdr_prio'], optel['table cmn_match_criteria'], optel['table hdr_nm'], optel['table hdr_ihc'], optel['table hdr_pc'], optel['table hdr_ta'], optel['table hdr_pa'], optel['table hdr_comment']]
        row_pri = '10'
        test_pri = str(random.randint(20000,65534))
        data = [test_pri]
        test_protocol = random.choice(['ip', 'tcp', 'udp', 'icmp', '250'])
        src_ip = '%s.%s.0.0/%s' % (random.randint(1,126), random.randint(0,255), '16')
        dst_ip = "%s.0.0.0/%s" % (random.randint(1,126), 16)
        dscp = str(random.randint(0,63))
        mc_domain = genRandomChar('alphabet', 6)
        geo_loc = genRandomChar('alphabet', 6)
        mc = 'Domain %s,  Location %s,  Protocol %s,  DSCP %s,  Interface lan0.3,  Source IP/Subnet %s,  Dest IP/Subnet %s' % (
             mc_domain,geo_loc,test_protocol,dscp,src_ip,dst_ip)
        data.append(mc)
        data.append(random.choice(opt.be.select(comment='Network Memory', section=opt.tb.select(row_pri, optel['table hdr_nm'])['loc']).options))
        data.append(random.choice([True, False]))
        data.append(random.choice([True, False]))
        data.append(True)
        data.append(random.choice(opt.be.select(comment='Protocol Accel', section=opt.tb.select(row_pri, optel['table hdr_pa'])['loc']).options))
        data.append(genRandomChar('alphabet', 12))
        hdr_data = {}
        for i,hdr in enumerate(hdrs):
            hdr_data[hdr] = data[i]
        self.step.genInfo('Set values: %s' % hdr_data)
        opt.tb.set(value=hdr_data)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the rule is changed by checking web page.')
        exp_dt = [data[0], data[-1]]
        table_data = opt.tb.data([optel['table hdr_prio'],optel['table hdr_comment']])
        assert_true(exp_dt in table_data)
        rest_data = opt.getMapsDataByRest()[map2]
        data.insert(-2, '')
        self.step.genInfo('Expected data: %s<<<+++++>>>> Rest data: %s' % (data, rest_data))
        assert_true(data in  rest_data)
        
        self.step.genStep('Add a new rule and verify priority of the new rule is increased by 10 based on the last one.')
        btn_add.click()
        new_pri = (int(data[0])/10 +1)*10
        assert_true([str(new_pri)] in self.opt.tb.data(['Priority']))
        
        self.step.genStep('Delete the new rule in map "%s".' % map2)
        total_rules = opt.getRulesNum()['total']
        opt.tb.delete()
        map2_data = opt.tb.data([''], False)
        rule_num = len(opt.getDefRulesByRest()) + 2 -1
        self.step.genStep('Verify "Total Entries:" is decreased by %s.' % rule_num)
        assert_equal(opt.getRulesNum()['total'], total_rules - rule_num)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the rule is delete by Rest URL.')
        rest_data = opt.getMapsDataByRest()[map2]
        self.step.genInfo('Map data: %s, rest data: %s' % (map2_data, rest_data))
        assert_true(assertRecordsEqual(map2_data, rest_data))
        
    def tearDown(self):
        try:
            self.opt.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
