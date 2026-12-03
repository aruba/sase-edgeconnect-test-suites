import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_rules_cancel
]
class TestSecuritypoliciesRulesCancel(unittest.TestCase):
    """
    VXOA-45081: [VXOA-Configuration-Security Policies] Verify the cancel button works well in the matrix view edit rules dialog of the Security Policies page
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.page.vtb = self.page.tb(table=self.page.el['text edit_rules_title'])

    def test_securitypolicies_rules_cancel(self):

        self.step.genStep("Clear the table data.")
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(10)

        self.step.genStep("Open the edit rules dialog.")
        self.page.be.button(ui_name=self.page.el['button def_matrix_view']).click()
        self.page.be.icon(attr=self.page.el['icon matrix_cell_allow']).click()

        self.step.genStep("Click button the %s to add the first rule." % self.page.el['button r_add_rule'])
        self.page.be.button(ui_name=self.page.el["button r_add_rule"], section=self.page.el['text edit_rules_title']).click()
        first_pri = '10'
        self.page.vtb.set(value={self.page.el['table t_priority']: first_pri})
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()

        self.step.genStep("Click the %s button" % self.page.el['button def_apply'])
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(10)
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()
        self.org_data = self.page.vtb.data()

        self.step.genStep("Click button the %s to add the second rule." % self.page.el['button r_add_rule'])
        self.page.be.button(ui_name=self.page.el["button r_add_rule"], section=self.page.el['text edit_rules_title']).click()
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()

        self.step.genStep("Click the %s button" % self.page.el['button def_cancel'])
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(10)

        self.step.genStep("Verify only the first rule and the default rule are displayed in the table")
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()
        self.cur_data = self.page.vtb.data()
        assert_equal(self.org_data, self.cur_data)

        self.step.genStep("Click button the %s to add the second rule." % self.page.el['button r_add_rule'])
        self.page.be.button(ui_name=self.page.el["button r_add_rule"], section=self.page.el['text edit_rules_title']).click()
        second_pri = '20'
        self.page.vtb.set(value={self.page.el['table def_priority']: second_pri})
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()

        self.step.genStep("Click the %s button" % self.page.el['button def_apply'])
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(10)
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()
        self.org_data = self.page.vtb.data()

        self.step.genStep("Delete the second rule.")
        self.page.vtb.delete(row=second_pri)

        self.step.genStep("Verify the second rule is deleted.")
        self.cur_data = self.page.vtb.data()
        assert_not_equal(self.org_data, self.cur_data)
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()

        self.step.genStep("Click the %s button" % self.page.el['button def_cancel'])
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(10)

        self.step.genStep("Verify the second rule is restored.")
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()
        self.cur_data = self.page.vtb.data()
        assert_equal(self.org_data, self.cur_data)

        self.step.genStep("Modify the first rule.")
        self.action = self.page.vtb.select(row=first_pri, column=self.page.el["table def_action"], click=1)['loc'].text.split('\n')
        self.logging = self.page.vtb.select(row=first_pri, column=self.page.el["table def_logging"], click=1)['loc'].text.split('\n')

        mc = 'Protocol udp,  Interface lan1,  Source IP/Subnet %s/32' % genIpAddr()[0]
        self.page.vtb.set(row=first_pri, value={self.page.el['table def_match_criteria']: mc,
                                               self.page.el['table def_action']: self.action[0],
                                               self.page.el['table def_enabled']: False,
                                               self.page.el['table def_logging']: self.logging[1],
                                               self.page.el['table def_tag']: genRandomChar('alphabet', 8),
                                               self.page.el['table def_comment']: genRandomChar('alphabet', 8)})

        self.step.genStep("Verify the first rule is modified.")
        self.cur_data = self.page.vtb.data()
        assert_not_equal(self.org_data, self.cur_data)
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()

        self.step.genStep("Click the %s button" % self.page.el['button def_cancel'])
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(10)

        self.step.genStep("Verify the first rule is restored.")
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()
        self.cur_data = self.page.vtb.data()
        assert_equal(self.org_data, self.cur_data)

    def tearDown(self):
        try:
            self.page.vtb.delete()
            self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click()
            self.page.waitWaitingDialogInvisiable(10)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
