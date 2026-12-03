import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyMaxEntries
]
class TestQosPolicyMaxEntries(unittest.TestCase):
    """
    Verify 200 max entries can be applied.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.qos = QoS()
        self.qos.restoreMap()
        self.qosel = dict(list(self.qos.ens.items())+list(self.qos.el.items()))
        
    def test_qosPolicyMaxEntries(self):
        qos = self.qos
        qosel = self.qosel
        
        self.step.genStep("Add a new map.")
        map1 = genRandomChar('alphabet', 8)
        qos.addMap(map1)
        qos.be.select(ui_name=qosel['select select_map']).set(map1)
        
        max_ents = applianceGet(RestURL.SCALARS)['maxQoSMapEntries']
        org_ents = qos.getRulesNum()['total']
        self.step.genStep('Add rules untill it reaches MAX limit: %s.' % max_ents)
        for i in range(org_ents, max_ents):
            qos.be.button(ui_name=qosel['button add_rule']).click()
        
        self.step.genStep('Click Apply button.')
        qos.be.button(ui_name=qosel['button apply']).click()
        qos.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify msg "%s" is returned.' % qosel['text apply_success_msg'])
        msg_bar = qos.be.icon(attr=qos.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, qosel['text apply_success_msg'])
        
        self.step.genStep('Verify "Total Entries:" is displayed correctly.')
        assert_equal(int(qos.getRulesNum()['total']), max_ents)
        
        self.step.genStep('Verify %s entries are saved.' % max_ents)
        assert_equal(len(qos.parseQoSRest()[map1])-1, max_ents)
        
        self.step.genStep('Click Add Rule button one more time.')
        qos.be.button(ui_name=qosel['button add_rule']).click(1)
        
        max_msg = qosel['text max_entries'] % max_ents
        self.step.genStep('Verify alert "%s" is displayed.' % max_msg)
        alert = Sel().alert('text')
        Sel().alert('ok')
        assert_equal(alert, max_msg)
        
        self.step.genStep('Verify "Total Entries:" is displayed correctly.')
        assert_equal(int(qos.getRulesNum()['total']), max_ents)
        
    def tearDown(self):
        try:
            self.qos.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
