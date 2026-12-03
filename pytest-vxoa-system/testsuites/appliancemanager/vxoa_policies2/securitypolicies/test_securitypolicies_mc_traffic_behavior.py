import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_mc_traffic_behavior
]
class TestSecuritypoliciesMcTrafficBehavior(VxoaPolicyMcSelectTemp, unittest.TestCase):
    """
    VXOA-45025: [VXOA-Configuration-Security Policies] Verify all operation about "Protocol" works well in window "Match Criteria".
    author: jlin
    """
    def init(self):
        self.page = ConfSecurityPolicies()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox traffic_behavior']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.def_val = 'Idle'
        self.org_vals = ['Match Everything']
        self.rest_all_values = ['Idle', 'Voice', 'Video_Conferencing', 'Video_Streaming', 'Bulk_Data_Transfer', 'Interactive', 'Undetermined']
        self.sel_vals = [random.choice(self.rest_all_values), random.choice(self.rest_all_values), random.choice(self.rest_all_values)]

    def before(self):
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()


    def verifyForSave(self, pri, sum_str):
        self.step.genStep('Verify summary text is right.')
        sum_str = self.els['text def_mc_val1'] if sum_str.endswith('any') else sum_str
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()

        self.step.genStep('Verify field of "{}" for this rule is right.'.format(self.els['table cmn_match_criteria']))
        self.page.tb.set(value={self.els['table cmn_pri']: pri})  # bug VXOA-46223
        tb_dt = [x for x in self.page.tb.data([self.els['table cmn_pri'], self.els['table cmn_match_criteria']]) if x[0] == pri]
        assert_equal(sum_str, tb_dt[0][1])

        self.step.genStep('Click apply button and verify successful message is showed.')
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.page.waitWaitingDialogInvisiable()
        self.page.tb.set(row=pri, value={self.els['table cmn_pri']: pri})  # bug

        self.step.genStep('Reopen MC window and verify all MC setting is right through checking web UI.')
        self.openMcWin()
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc(pri)
        sum_str_lst = sorted(re.split(r',\s*', sum_str))
        rest_mc_lst = sorted(re.split(r',\s*', self.rest_mc))
        assert_equal(sum_str_lst, rest_mc_lst)

    def getRestMc(self, pri):
        rest_data = self.page.parseRest(applianceGet(self.page.rest)['map1'])
        chk_dt = [x for x in rest_data if x[2] == pri]
        self.rest_mc = chk_dt[0][3]

    def test_securitypolicies_mc_traffic_behavior(self):
        self.vxoaPolicyMcSelectTemp()

    def tearDown(self):
        try:
            self.step.genStep('Delete all policies.')
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
            self.page.waitWaitingDialogInvisiable()

            self.step.genStep('Delete test ACLs.')
            acl = Acl()
            acl.acl.delAllACLs()

            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
