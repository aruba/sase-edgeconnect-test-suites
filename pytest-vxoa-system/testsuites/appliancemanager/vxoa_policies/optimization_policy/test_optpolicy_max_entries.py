import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyMaxEntries
]
class TestOptPolicyMaxEntries(unittest.TestCase):
    """
    Verify 200 max entries can be applied.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.opt = Optimization()
        self.opt.restoreMap()
        self.optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        
    def test_optPolicyMaxEntries(self):
        opt = self.opt
        optel = self.optel
        
        self.step.genStep("Add a new map.")
        map1 = genRandomChar('alphabet', 8)
        opt.addMap(map1)
        
        max_ents = applianceGet(RestURL.SCALARS)['maxOptMapEntries']
        org_ents = opt.getRulesNum()['total']
        self.step.genStep('Add rules untill it reaches MAX limit: %s.' % max_ents)
        btn_addrule = opt.be.button(ui_name=optel['button add_rule'])
        for i in range(org_ents, max_ents):
            btn_addrule.click()
        
        self.step.genStep('Click Apply button.')
        opt.be.button(ui_name=optel['button apply']).click()
        opt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify msg "%s" is returned.' % optel['text apply_success_msg'])
        msg_bar = opt.be.icon(attr=opt.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, optel['text apply_success_msg'])
        
        self.step.genStep('Verify "Total Entries:" is displayed correctly.')
        assert_equal(int(opt.getRulesNum()['total']), max_ents)
        
        self.step.genStep('Verify %s entries are saved.' % max_ents)
        assert_equal(len(opt.getMapsDataByRest()[map1])-1, max_ents)
        
        self.step.genStep('Click Add Rule button one more time.')
        opt.be.button(ui_name=optel['button add_rule']).click(2)
        
        max_msg = optel['text max_entries'] % max_ents
        self.step.genStep('Verify alert "%s" is displayed.' % max_msg)
        alert = Sel().alert('text')
        Sel().alert('ok')
        assert_equal(alert, max_msg)
        
        self.step.genStep('Verify "Total Entries:" is displayed correctly.')
        assert_equal(int(opt.getRulesNum()['total']), max_ents)
        
    def tearDown(self):
        try:
            self.opt.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
