import pytest
from api.common.apmgm_dependency import *
from copy import deepcopy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyAddBorderRules
]
class TestOptPolicyAddBorderRules(unittest.TestCase):
    """
    Verify the border-priority rules can be added.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.opt = Optimization()
        self.optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        
    def test_optPolicyAddBorderRules(self):
        opt = self.opt
        optel = self.optel
        rules_pri = [9999, 10001, 10059, 10061, 10069, 10072, random.randint(1, 9998),  random.randint(10073,65534)]
        self.rules_added = []
        for pri in rules_pri:
            self.step.genStep('Click "Add Rule" button to create a new rule')
            opt.be.button(ui_name=optel['button add_rule']).click()
            self.step.genStep('Set the priority as %s' % pri)
            opt.tb.set(value={optel['table hdr_prio']:pri})
            self.step.genStep('Click button apply.')
            opt.be.button(ui_name=optel['button apply']).click()
            opt.waitWaitingDialogInvisiable()
            self.step.genStep('Verify successful message is showed.')
            assert_true(opt.be.text(ui_name=optel['text successful_msg']).is_displayed())
            self.rules_added.append(pri)
        
    def tearDown(self):
        try:
            self.step.genStep('Delete all the test rules.')
            for pri in self.rules_added:
                self.opt.tb.delete(row=str(pri))
            self.opt.be.button(ui_name=self.optel['button apply']).click()
            self.opt.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
