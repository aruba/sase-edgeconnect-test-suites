import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyUseAppGroup
]
class TestOptPolicyUseAppGroup(unittest.TestCase):
    """
    Verify app group defined by user can be used in optimization policy.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_optPolicyUseAppGroup(self):
        self.step.genStep('Pick up an app group via rest.')
        ag = ConfAppGroup()
        ag_name = random.choice([x[0] for x in ag.parseAGRest()])
        
        self.step.genStep('Create an optimization map.')
        opt = self.opt = Optimization()
        optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        opt_map = genRandomChar('alphabet', 8)
        time.sleep(2)
        opt.addMap(opt_map)
        opt.be.select(ui_name=optel['select select_map']).set(opt_map)
        
        self.step.genStep('Add a new rule with the app group configured and click Apply.')
        opt_org_rules = opt.tb.data([''], False)
        opt.be.button(ui_name=optel['button add_rule']).click()
        opt.tb.set(value={optel['table hdr_match_criteria']: 'Application Group %s' % ag_name})
        opt.be.button(ui_name=optel['button apply']).click()
        opt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the new rule with app group is saved by Rest URL.')
        assert_true(['Application Group %s' % ag_name] in opt.tb.data([optel['table hdr_match_criteria']]))
        opt_aft_rules = opt.tb.data([''], False)
        opt_rest_rules = opt.getMapsDataByRest()[opt_map]
        self.step.genInfo('Table data: %s, rest data: %s.' % (opt_aft_rules, opt_rest_rules))
        assert_true(assertRecordsEqual(opt_aft_rules, opt_rest_rules))
        
    def tearDown(self):
        try:
            self.opt.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
