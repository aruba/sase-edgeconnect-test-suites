import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_table_search
]
class TestSecuritypoliciesTableSearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    VXOA-45011: [VXOA-Configuration-Security Policies] Verify the search function works well in the table view of the Security Policies page
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))

    def before(self):
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.tables = [self.page.tb]
        self.search_columns = [x.index for x in self.tables]

        self.step.genStep('Click button "%s".' % self.els['button def_add_rule'])
        btn_add_rule = self.page.be.button(ui_name=self.els['button def_add_rule'])
        btn_add_rule.click(0.5)
        btn_add_rule.click(0.5)

    def test_securitypolicies_table_search(self):
        self.vxoaTableSearchTemp()

