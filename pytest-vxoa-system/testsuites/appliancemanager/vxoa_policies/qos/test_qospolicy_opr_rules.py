import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyOprRules
]
class TestQosPolicyOprRules(unittest.TestCase):
    """
    Verify new rule can be added, updated, and deleted.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.qos = QoS()
        self.qosel = dict(list(self.qos.ens.items())+list(self.qos.el.items()))
    
    def __verifyBtnStat(self, status):
        self.step.genStep("Verify the buttons Apply and Cancel status: %s." % status)
        assert_equal(self.qos.be.button(ui_name=self.qosel['button apply']).is_enabled(), status[0])
        assert_equal(self.qos.be.icon(attr=self.qosel['icon cancel']).is_enabled(), status[1])
    
    def __applyAndVerifyMsg(self):
        self.__verifyBtnStat([True, True])
        self.step.genStep('Click Apply button.')
        self.qos.be.button(ui_name=self.qosel['button apply']).click()
        self.qos.waitWaitingDialogInvisiable()
        self.step.genStep('Verify message "%s" is displayed.' % self.qosel['text apply_success_msg'])
        msg_bar = self.qos.be.icon(attr=self.qos.be.el['common_element']['icon global_msg'], comment="Global Message")
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.qosel['text apply_success_msg'])
        self.__verifyBtnStat([False, False])
    
    def test_qosPolicyOprRules(self):
        qos = self.qos
        qosel = self.qosel
        
        map1 = genRandomChar('alphabet', 8)
        map2 = genRandomChar('alphabet', 7)
        
        self.step.genStep('Create a new map "%s".' % map1)
        qos.addMap(map1)
        qos.be.select(ui_name=qosel['select select_map']).set(map1)
        qos.tb.delete()
        total_rules = qos.getRulesNum()['total']
        self.step.genStep('Click "Add Rule" to create an entry.')
        qos.be.button(ui_name=qosel['button add_rule']).click()
        map1_data = qos.tb.data([''], False)
        self.step.genStep('Verify "Total Entries:" is increased by 1.')
        assert_equal(qos.getRulesNum()['total'], total_rules+1)
        
        self.step.genStep('Create another new map "%s".' % map2)
        qos.addMap(map2)
        qos.be.select(ui_name=qosel['select select_map']).set(map2)
        qos.tb.delete()
        total_rules = qos.getRulesNum()['total']
        self.step.genStep('Click "Add Rule" to create an entry.')
        qos.be.button(ui_name=qosel['button add_rule']).click()
        map2_data = qos.tb.data([''], False)
        self.step.genStep('Verify "Total Entries:" is increased by 1.')
        assert_equal(qos.getRulesNum()['total'], total_rules+1)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify above changes are saved by Rest URL.')
        rest_data = qos.parseQoSRest()
        self.step.genInfo('Map data: %s, rest data: %s' % (map1_data, rest_data[map1]))
        assert_true(assertRecordsEqual(map1_data, rest_data[map1]))
        self.step.genInfo('Map data: %s, rest data: %s' % (map2_data, rest_data[map2]))
        assert_true(assertRecordsEqual(map2_data, rest_data[map2]))
        
        self.step.genStep('Update the new rule in map "%s".' % map1)
        qos.be.select(ui_name=qosel['select select_map']).set(map1)
        self.step.genInfo('Generate some data.')
        dscp_name = random.randint(0,63)
        qos.tb.set(row=1,value={qosel['table hdr_prio']:str(random.randint(1, 9999)), qosel['table hdr_comment']:genRandomChar("alphabet", 8)})
        qos.tb.set(row=1,value={qosel['table hdr_match_criteria']: 'DSCP %s' % dscp_name,qosel['table hdr_tc']:'',qosel['table hdr_lan']:'',qosel['table hdr_wan']:''})

        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify rule is updated by Rest URL.')
        table_data = qos.tb.data([''], False)
        rest_data = qos.parseQoSRest()[map1]
        self.step.genInfo('Map data: %s, rest data: %s' % (table_data, rest_data))
        assert_true(assertRecordsEqual(table_data, rest_data))
        
        self.step.genStep('Delete the new rule in map "%s".' % map2)
        qos.be.select(ui_name=qosel['select select_map']).set(map2)
        total_rules = qos.getRulesNum()['total']
        qos.tb.delete()
        time.sleep(2)
        map2_data = qos.tb.data([''], False)
        self.step.genStep('Verify "Total Entries:" is decreased by 1.')
        assert_equal(qos.getRulesNum()['total'], total_rules-1)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the rule is delete by Rest URL.')
        rest_data = qos.parseQoSRest()[map2]
        self.step.genInfo('Map data: %s, rest data: %s' % (map2_data, rest_data))
        assert_true(assertRecordsEqual(map2_data, rest_data))
        
    def tearDown(self):
        try:
            self.qos.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
