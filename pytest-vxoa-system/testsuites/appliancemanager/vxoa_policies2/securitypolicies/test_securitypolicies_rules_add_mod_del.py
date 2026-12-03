import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_rules_add_mod_del
]
class TestSecuritypoliciesRulesAddModDel(unittest.TestCase):
    """
    VXOA-45039: [VXOA-Configuration-Security Policies] Verify the add/modify/delete function works well in the matrix view of the Security Policies edit rules dialog
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.page.vtb = self.page.tb(table=self.page.el['text edit_rules_title'])
        self.common_el = self.page.be.el['common_element']

    def add(self):
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el["button def_matrix_view"]).click()
        self.page.be.icon(attr=self.page.el['icon matrix_cell_allow']).click()
        self.action = []
        # for priority in ['10', '20', '30', '40']:
        for priority in ['10']:
            self.page.be.button(ui_name=self.page.el["button r_add_rule"],
                                section=self.page.el['text edit_rules_title']).click()
            if self.action == []:
                self.action = self.page.vtb.select(row=1, column=self.page.el["table t_action"], click=1)['loc'].text.split('\n')
                self.logging = self.page.vtb.select(row=1, column=self.page.el["table t_logging"], click=1)['loc'].text.split('\n')

            mc = 'Protocol tcp,  Interface lan0,  Source IP/Subnet %s/32' % genIpAddr()[0]
            self.page.vtb.set(value={self.page.el['table t_priority']: priority,
                                     self.page.el['table t_match_criteria']: mc,
                                     self.page.el['table t_action']: self.action[0],
                                     self.page.el['table t_enabled']: False,
                                     self.page.el['table t_logging']: self.logging[1],
                                     self.page.el['table t_tag']: genRandomChar('alphabet', 8),
                                     self.page.el['table t_comment']: genRandomChar('alphabet', 8)
                                     })
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()
        self.verify()

    def modify(self):
        # for priority in ['10', '20', '30', '40']:
        for priority in ['10']:
            mc = 'Protocol udp,  Interface lan1,  Source IP/Subnet %s/32' % genIpAddr()[0]
            self.page.vtb.set(row=priority, value={self.page.el['table t_match_criteria']: mc,
                                                   self.page.el['table t_action']: self.action[1],
                                                   self.page.el['table t_logging']: self.logging[2],

                                                   self.page.el['table t_enabled']: True,
                                                   self.page.el['table t_tag']: genRandomChar('alphabet', 8),
                                                   self.page.el['table t_comment']: genRandomChar('alphabet', 8)
                                                   })
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.icon(attr=self.page.el['icon matrix_cell_policy']).click()
        self.verify()

    def delete(self):
        self.page.vtb.delete()
        self.page.be.button(ui_name=self.page.el['button r_ok'], section=self.page.el['text edit_rules_title']).click()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.icon(attr=self.page.el['icon matrix_cell_allow']).click()
        self.verify()

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        self.ap_rst = self.page.parseRest(applianceGet(self.page.rest)['map1'], default_view=False)
        self.ui_rep = self.page.vtb.data()
        self.step.genInfo('UI data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))

    def test_securitypolicies_rules_add_mod_del(self):

        self.step.genStep("Add a new rule.")
        self.add()

        self.step.genStep("Modify the rule.")
        self.modify()

        self.step.genStep("Delete the rule.")
        self.delete()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()




