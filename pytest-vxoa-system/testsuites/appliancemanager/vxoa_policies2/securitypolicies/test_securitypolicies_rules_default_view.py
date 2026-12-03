import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_rules_default_view
]
class TestSecuritypoliciesRulesDefaultView(unittest.TestCase):
    """
    VXOA-45033: [VXOA-Configuration-Security Policies] Verify the default view of the matrix view of the Security Policies edit rules dialog
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.def_keys = [' r_']
        self.def_header_keys = ['table t_']
        self.exp_btn_status = {self.page.el['button r_add_rule']: True, self.page.el['button r_ok']: False, self.page.el['button r_cancel']: False}
        self.common_el = self.page.be.el['common_element']

    def test_securitypolicies_rules_default_view(self):

        self.step.genStep("Open Edit rule dialog and add a rule.")
        self.page.be.button(ui_name=self.page.el["button def_matrix_view"]).click()
        self.page.be.icon(attr=self.page.el['icon matrix_cell_allow']).click()
        self.page.be.button(ui_name=self.page.el["button r_add_rule"], section=self.page.el['text edit_rules_title']).click()
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()

        self.step.genStep("Reopen Edit rule dialog.")
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()

        self.step.genStep("Verify the dialog title.")
        assert_true(self.page.be.text(ui_name=self.page.el['text edit_rules_title']).is_displayed())

        self.step.genStep("Verify all elements are displayed.")
        self.verifyApplyCancelButtons()
        self.verifyDefaultElements()
        self.verifyTable()

        self.step.genStep("Verify edit dialog can be closed.")
        self.page.be.button(ui_name=self.page.el['button close_dialog'], section=self.page.el['text edit_rules_title']).click()
        assert_false(self.page.be.icon(attr=self.page.el['icon dialog'], attr_partial=False).is_displayed())

    def verifyApplyCancelButtons(self):
        self.step.genInfo("Verify '%s' is displayed." % self.page.el['button r_ok'])
        assert_true(self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).is_displayed())
        self.step.genInfo("Verify '%s' is disabled." % self.page.el['button r_ok'])
        assert_false(self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).is_enabled())
        self.step.genInfo("Verify '%s' is displayed." % self.page.el['button r_cancel'])
        assert_true(self.page.be.button(ui_name=self.page.el['button r_cancel'], section=self.page.el['text edit_rules_title']).is_displayed())
        self.step.genInfo("Verify '%s' is disabled." % self.page.el['button r_cancel'])
        assert_false(self.page.be.button(ui_name=self.page.el['button r_cancel'], section=self.page.el['text edit_rules_title']).is_enabled())

    def verifyDefaultElements(self):
        for key, val in list(self.page.be.dict_filter(self.page.el, self.def_keys).items()):
            if val in [self.page.el['button r_ok'], self.page.el['button r_cancel']]: continue
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.page.el['text edit_rules_title']).is_displayed())
            if val in self.exp_btn_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val, "enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(self.page.be.button(ui_name=val, section=self.page.el['text edit_rules_title']).is_enabled() == self.exp_btn_status[val])

    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = sorted(self.page.be.dict_filter(self.page.el, self.def_header_keys).values())
        self.page.vtb = self.page.tb(table=self.page.el['text edit_rules_title'])
        act_hdr = sorted([x for x in self.page.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr, act_hdr))
        assert_equal(exp_hdr, act_hdr)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


