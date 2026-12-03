import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyUseTrafficClass
]
class TestQosPolicyUseTrafficClass(unittest.TestCase):
    """
    Verify traffic class defined by user can be used in qos policy.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def __parseTCsInShaper(self):
        raw_tb = self.shaper.tb.data([self.shaper.el['table hdr_id'], self.shaper.el['table hdr_tn']])
        tc_list = []
        for row in raw_tb:
            if row[1] == '':
                tc_list.append(row[0])
            else:
                tc_list.append("%s - %s" % (row[0], row[1]))
        tc_list.sort()
        return tc_list
    
    def test_qosPolicyUseTrafficClass(self):
        self.step.genStep('Reverse Traffic Classes table in Shaper and click Apply.')
        shaper = self.shaper = Shaper()
        el = shaper.el
        shaper.tb = shaper.tb(index=el['table hdr_id'], table=shaper.be.icon(attr=el['icon table_outbd'], ignore_hidden=True).xpath)
        shaper.deleteInterfaces()
        orig_tc = shaper.tb.data([el['table hdr_tn']])
        for i,n in enumerate(reversed(range(1,11))):
            shaper.tb.select(row=str(n))
            shaper.tb.set(value={el['table hdr_tn']:orig_tc[i][0]})
        shaper.be.button(ui_name=el['button apply']).click()
        shaper.waitWaitingDialogInvisiable()
        shaper_tcs = self.__parseTCsInShaper()
        
        self.step.genStep('Create a QoS map.')
        qos = self.qos = QoS()
        qosel = dict(list(self.qos.ens.items())+list(self.qos.el.items()))
        qos_map = genRandomChar('alphabet', 8)
        qos.addMap(qos_map)
        qos.be.select(ui_name=qosel['select select_map']).set(qos_map)
        
        self.step.genStep("Add a new rule and verify the traffic classes list is consistent with Shaper's.")
        qos.be.button(ui_name=qosel['button add_rule']).click()
        qos_tcs = qos.be.select(section=qos.tb.select(column=qosel['table hdr_tc'])['loc']).options
        qos_tcs.sort()
        self.step.genInfo('Shaper tcs: %s, qos tcs: %s.' % (shaper_tcs, qos_tcs))
        assert_equal(shaper_tcs, qos_tcs)
        
        self.step.genStep('Verify the existing rules are updated with the new traffic classes.')
        existing_tcs = qos.tb.data([qosel['table hdr_tc']])
        for i in existing_tcs:
            assert_true(i[0] in qos_tcs)
        
        self.step.genStep('Configured the new rule with a TC and click Apply.')
        tc = random.choice(qos_tcs)
        qos.tb.set(value={qosel['table hdr_tc']:tc})
        qos.be.button(ui_name=qosel['button apply']).click(5)
        qos.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the new rule with UDA is saved by Rest URL.')
        assert_true([tc] in qos.tb.data([qosel['table hdr_tc']]))
        qos_curr_rules = qos.tb.data([''], False)
        qos_rest_rules = qos.parseQoSRest()[qos_map]
        self.step.genInfo('Table data: %s, rest data: %s.' % (qos_curr_rules, qos_rest_rules))
        assert_true(assertRecordsEqual(qos_curr_rules, qos_rest_rules))
        
        self.step.genStep('Restore the traffic classes table to default settings in Shaper and click Apply.')
        shaper.menu.select()
        shaper.waitWaitingDialogInvisiable()
        time.sleep(5)
        for i,n in enumerate(range(1,11)):
            shaper.tb.select(row=str(n))
            shaper.tb.set(value={el['table hdr_tn']:orig_tc[i][0]})
        shaper.be.button(ui_name=el['button apply']).click()
        shaper.waitWaitingDialogInvisiable()
        shaper_tcs = self.__parseTCsInShaper()
        
        self.step.genStep('Verify the traffic classes in QoS are changed accordingly.')
        qos.menu.select()
        qos.waitWaitingDialogInvisiable()
        time.sleep(5)
        qos.be.select(ui_name=qosel['select select_map']).set(qos_map)
        qos.be.button(ui_name=qosel['button add_rule']).click()
        qos_tcs = qos.be.select(section=qos.tb.select(column=qosel['table hdr_tc'])['loc']).options
        qos_tcs.sort()
        self.step.genInfo('Shaper tcs: %s, qos tcs: %s.' % (shaper_tcs, qos_tcs))
        assert_equal(shaper_tcs, qos_tcs)
        
        self.step.genStep('Verify the existing rules are updated with the new traffic classes.')
        existing_tcs = qos.tb.data([qosel['table hdr_tc']])
        for i in existing_tcs:
            assert_true(i[0] in qos_tcs)
        
    def tearDown(self):
        try:
            self.qos.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
