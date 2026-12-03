import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyUseACL
]
class TestOptPolicyUseACL(unittest.TestCase):
    """
    Verify ACL defined by user can be used in optimization policy.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_optPolicyUseACL(self):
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
        
        self.step.genStep('Create an optimization map.')
        opt = self.opt = Optimization()
        optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        opt_map = genRandomChar('alphabet', 8)
        opt.addMap(opt_map)
        
        self.step.genStep('Add a new rule with the acl configured and click Apply.')
        opt_org_rules = opt.tb.data([''], False)
        opt.be.button(ui_name=optel['button def_add_entry']).click()
        opt.tb.set(value={optel['table hdr_match_criteria']: 'ACL %s' % acl_name})
        opt.be.button(ui_name=optel['button def_apply']).click()
        opt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the new rule with acl is saved by Rest URL.')
        assert_true(['ACL %s' % acl_name] in opt.tb.data([optel['table hdr_match_criteria']]))
        opt_aft_rules = opt.tb.data([''], False)
        opt_rest_rules = opt.getMapsDataByRest()[opt_map]
        self.step.genInfo('Table data: %s, rest data: %s.' % (opt_aft_rules, opt_rest_rules))
        assert_true(assertRecordsEqual(opt_aft_rules, opt_rest_rules))
        
        self.step.genStep('Delete the acl and click Apply.')
        acl.menu.select()
        acl.waitWaitingDialogInvisiable()
        time.sleep(2)
        acl.delAllACLs()
        acl.be.button(ui_name=aclel['button def_apply']).click()
        acl.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify opt rule with this acl is removed.')
        opt.menu.select()
        opt.waitWaitingDialogInvisiable()
        time.sleep(2)
        opt.be.select(ui_name=optel['select select_map']).set(opt_map)
        opt_cur_rules = opt.tb.data([''], False)
        self.step.genInfo('Original data: %s, current data: %s.' % (opt_org_rules, opt_cur_rules))
        assert_true(assertRecordsEqual(opt_org_rules, opt_cur_rules))
        
    def tearDown(self):
        try:
            self.opt.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
