import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.testOptPolicyMcDefView
]
class TestOptPolicyMcDefVeiw(VxoaPolicyMcDefViewTemp, unittest.TestCase):
    """
    Sel-1186:Verify default view of Match Criteria is right.
    author: zzhou
    """
    def init(self):
        self.page = Optimization()        
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        
    def before(self):
        self.step.genStep('Verify the default rule can not be deleted.')
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep("Verify field 'Match Criteria' of rule 65535 in default map1 is right and can't be edited.")
        fd_mc = self.page.be.icon(attr=self.els['icon fd_mc'], section='65535', ignore_hidden=True, axes='following-sibling')
        assert_equal(fd_mc.text, self.els['text def_mc_val1'])
        assert_true('disabled' in fd_mc.attr_class)
        
        self.step.genStep("Add a new map and verify field 'Match Criteria' of rule 65535 in this map is right and can't be edited.")
        self.page.be.button(ui_name=self.els['button add_map']).click(1)
        self.page.be.inputbox(ui_name=self.els['inputbox map_name'], section=self.els['text dlg_title_create_map']).set(genRandomChar('alphabet', 8))
        self.page.be.button(ui_name=self.els['button add'], section=self.els['text dlg_title_create_map']).click(1)
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
        self.page.waitWaitingDialogInvisiable()

        fd_mc = self.page.be.icon(attr=self.els['icon fd_mc'], section='65535', ignore_hidden=True, axes='following-sibling')
        assert_equal(fd_mc.text, self.els['text def_mc_val1'])
        assert_true('disabled' in fd_mc.attr_class)
        
        self.step.genStep("Add a new rule to current map and verify default value of field 'Match Criteria' is right and can be edited.")
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        fd_mc = self.page.be.icon(attr=self.els['icon fd_mc'], ignore_hidden=True, axes='following-sibling')
        assert_equal(fd_mc.text, self.els['text def_mc_val1'])
        assert_false('disabled' in fd_mc.attr_class)
        
    def test_optPolicyMcDefView(self):
        self.vxoaPolicyMcDefViewTemp()
        
