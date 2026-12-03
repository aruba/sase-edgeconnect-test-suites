import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyUseAppGroup
]
class TestQosPolicyUseAppGroup(unittest.TestCase):
    """
    Verify app group can be used in qos policy.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_qosPolicyUseAppGroup(self):
        self.step.genStep('Pick up an app group via rest.')
        ag = ConfAppGroup()
        ag_name = random.choice([x[0] for x in ag.parseAGRest()])
        
        self.step.genStep('Create a QoS map.')
        qos = self.qos = QoS()
        qosel = dict(list(self.qos.ens.items())+list(self.qos.el.items()))
        qos_map = genRandomChar('alphabet', 8)
        qos.addMap(qos_map)
        qos.be.select(ui_name=qosel['select select_map']).set(qos_map)
        
        self.step.genStep('Add a new rule with the app group configured and click Apply.')
        qos_org_rules = qos.tb.data([''], False)
        qos.be.button(ui_name=qosel['button add_rule']).click()
        qos.tb.set(value={qosel['table hdr_match_criteria']: 'Application Group %s' % ag_name})
        qos.be.button(ui_name=qosel['button apply']).click()
        qos.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the new rule with app group is saved by Rest URL.')
        assert_true(['Application Group %s' % ag_name] in qos.tb.data([qosel['table hdr_match_criteria']]))
        qos_aft_rules = qos.tb.data([''], False)
        qos_rest_rules = qos.parseQoSRest()[qos_map]
        self.step.genInfo('Table data: %s, rest data: %s.' % (qos_aft_rules, qos_rest_rules))
        assert_true(assertRecordsEqual(qos_aft_rules, qos_rest_rules))
        
    def tearDown(self):
        try:
            self.qos.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
