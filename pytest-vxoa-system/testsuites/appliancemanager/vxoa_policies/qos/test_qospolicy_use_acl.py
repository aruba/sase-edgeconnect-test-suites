import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyUseACL
]
class TestQosPolicyUseACL(unittest.TestCase):
    """
    Verify ACL defined by user can be used in qos policy.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_qosPolicyUseACL(self):
        self.step.genStep('Create an ACL with a new rule and click Apply.')
        acl = Acl()
        aclel = acl.be.el['vxoa_conf_acl']
        acl_name = genRandomChar('alphabet', 8)
        acl.be.button(ui_name=aclel['button def_add_acl']).click(2)
        acl.be.inputbox(ui_name=aclel['inputbox acl_name'], ignore_hidden=True).set(acl_name)
        acl.be.button(ui_name=aclel['button add']).click(2)
        acl.be.button(ui_name=aclel['button def_add_entry']).click()
        acl.be.button(ui_name=aclel['button def_apply']).click()
        acl.waitWaitingDialogInvisiable()
        
        self.step.genStep('Create a QoS map.')
        qos = self.qos = QoS()
        qosel = dict(list(self.qos.ens.items())+list(self.qos.el.items()))
        qos_map = genRandomChar('alphabet', 8)
        qos.addMap(qos_map)
        qos.be.select(ui_name=qosel['select select_map']).set(qos_map)
        
        self.step.genStep('Add a new rule with the acl configured and click Apply.')
        qos_org_rules = qos.tb.data([''], False)
        qos.be.button(ui_name=qosel['button add_rule']).click()
        qos.tb.set(value={qosel['table hdr_match_criteria']: 'ACL %s' % acl_name})
        qos.be.button(ui_name=qosel['button apply']).click(5)
        qos.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the new rule with acl is saved by Rest URL.')
        assert_true(['ACL %s' % acl_name] in qos.tb.data([qosel['table hdr_match_criteria']]))
        qos_aft_rules = qos.tb.data([''], False)
        qos_rest_rules = qos.parseQoSRest()[qos_map]
        self.step.genInfo('Table data: %s, rest data: %s.' % (qos_aft_rules, qos_rest_rules))
        assert_true(assertRecordsEqual(qos_aft_rules, qos_rest_rules))
        
        self.step.genStep('Delete the acl and click Apply.')
        acl.menu.select()
        acl.waitWaitingDialogInvisiable()
        time.sleep(5)
        acl.delAllACLs()
        acl.be.button(ui_name=aclel['button def_apply']).click()
        acl.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify qos rule with this acl is removed.')
        qos.menu.select()
        qos.waitWaitingDialogInvisiable()
        time.sleep(5)
        qos.be.select(ui_name=qosel['select select_map']).set(qos_map)
        qos_cur_rules = qos.tb.data([''], False)
        self.step.genInfo('Original data: %s, current data: %s.' % (qos_org_rules, qos_cur_rules))
        assert_true(assertRecordsEqual(qos_org_rules, qos_cur_rules))
        
        
    def tearDown(self):
        try:
            self.qos.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
