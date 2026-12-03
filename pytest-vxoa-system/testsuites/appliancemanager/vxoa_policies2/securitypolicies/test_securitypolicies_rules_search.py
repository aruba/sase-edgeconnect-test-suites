import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_rules_search
]
class TestSecuritypoliciesRulesSearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    VXOA-45082: [VXOA-Configuration-Security Policies] [VXOA-Configuration-Security Policies] Verify the search function works well in the matrix view edit rules dialog of the Security Policies
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.page.vtb = self.page.tb(table=self.page.el['text edit_rules_title'], index=self.page.el['table t_priority'])

    def before(self):
        self.step.genStep("Clear the table data.")
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click()
        self.page.waitWaitingDialogInvisiable(10)

        self.step.genStep('Click Matrix View tab.')
        self.page.be.button(ui_name=self.els["button def_matrix_view"]).click()
        self.page.be.icon(attr=self.page.el['icon matrix_cell_allow']).click()

        self.tables = [self.page.vtb]
        self.search_columns = [x.index for x in self.tables]

        self.step.genStep('Click button "%s".' % self.els['button r_add_rule'])
        btn_add_rule = self.page.be.button(ui_name=self.els['button r_add_rule'], section=self.page.el['text edit_rules_title'])
        btn_add_rule.click(0.5)
        btn_add_rule.click(0.5)

    def test_securitypolicies_rules_search(self):
        self.vxoaTableSearchTemp()

