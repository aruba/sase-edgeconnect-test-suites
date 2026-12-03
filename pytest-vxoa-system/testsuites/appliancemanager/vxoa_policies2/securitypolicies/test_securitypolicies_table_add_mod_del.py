import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_table_add_mod_del
]
class TestSecuritypoliciesTableAddModDel(unittest.TestCase):
    """
    VXOA-45007: [VXOA-Configuration-Security Policies] Verify the add/modify/delete function works well in the table view of the Security Policies page
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()

    def add(self):
        time.sleep(5)
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        self.page.tb.delete()
        self.action = []
        self.zone = []
        # for priority in ['10', '20', '30', '40']:
        for priority in ['10']:
            self.page.be.button(ui_name=self.page.el["button def_add_rule"]).click()
            if self.action == []:
                self.zone = self.page.tb.select(row=1, column=self.page.el["table def_from_zone"], click=1)['loc'].text.split('\n')[1:]
                self.action = self.page.tb.select(row=1, column=self.page.el["table def_action"], click=1)['loc'].text.split('\n')
                self.logging = self.page.tb.select(row=1, column=self.page.el["table def_logging"], click=1)['loc'].text.split('\n')

            mc = 'Protocol tcp,  Interface lan0,  Source IP/Subnet %s/32' % genIpAddr()[0]
            self.page.tb.set(value={self.page.el['table def_from_zone']: self.zone[0],
                                     self.page.el['table def_to_zone']: self.zone[1],
                                     self.page.el['table def_priority']: priority,
                                     self.page.el['table def_match_criteria']: mc,
                                     self.page.el['table def_action']: self.action[0],
                                     self.page.el['table def_enabled']: False,
                                     self.page.el['table def_logging']: self.logging[1],
                                     self.page.el['table def_tag']: genRandomChar('alphabet', 8),
                                     self.page.el['table def_comment']: genRandomChar('alphabet', 8)
                                    })
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.verify()

    def modify(self):
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        # for priority in ['10', '20', '30', '40']:
        for priority in ['10']:
            mc = 'Protocol udp,  Interface lan1,  Source IP/Subnet %s/32' % genIpAddr()[0]
            self.page.tb.set(row=int(priority[0:1]), value={self.page.el['table def_from_zone']: self.zone[0],
                                                  self.page.el['table def_to_zone']: self.zone[1],
                                                  self.page.el['table def_match_criteria']: mc,
                                                  self.page.el['table def_action']: self.action[0],
                                                  self.page.el['table def_enabled']: False,
                                                  self.page.el['table def_logging']: self.logging[1],
                                                  self.page.el['table def_tag']: genRandomChar('alphabet', 8),
                                                  self.page.el['table def_comment']: genRandomChar('alphabet', 8)
                                                  })
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.verify()

    def delete(self):
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.verify()

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        self.ap_rst = self.page.parseRest(applianceGet(self.page.rest)['map1'], default_view=True)
        self.ui_rep = self.page.tb.data()
        self.step.genInfo('UI data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))

    def restore(self):
        self.page.delAllZones()

    def test_securitypolicies_table_add_mod_del(self):
        self.step.genStep("Add two firewall zones by rest api and wait for 1 min")
        self.page.addFirewallZoneByRest(count=2)
        time.sleep(60)
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(5)

        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath

        self.step.genStep("Add a new rule.")
        self.add()

        self.step.genStep("Modify the rule.")
        self.modify()

        self.step.genStep("Delete the rule.")
        self.delete()

    def tearDown(self):
        try:
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()




