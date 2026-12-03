import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_mc_interface
]
class TestSecuritypoliciesMcInterface (VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    VXOA-45029: [VXOA-Configuration-Security Policies] Verify all operation about "Interface" in window "Match Criteria" works well.
    author: jlin
    """
    def init(self):
        self.page = ConfSecurityPolicies()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox intf']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = ['Match Everything']
        self.filter_str = ['lan0', 'wan0.native']
        self.val_msg = self.els['text val_msg_intf']
        valid_opts = ['lan0', 'wan0'] + ['any.' + str(random.randint(1, 4094)), 'lan0.' + str(random.randint(1, 4094)),
                                         'lan1.' + str(random.randint(1, 4094)), 'lan2.' + str(random.randint(1, 4094))]
        self.random_values = [random.choice(valid_opts), random.choice(valid_opts), random.choice(valid_opts)]

    def before(self):
        time.sleep(1)
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()

    def verifyForSave(self, pri, sum_str):
        self.step.genStep('Verify summary text is right.')
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()

        self.step.genStep('Verify field of "{}" for this rule is right.'.format(self.els['table cmn_match_criteria']))
        tb_dt = self.page.tb.data([self.els['table cmn_pri'], self.els['table cmn_match_criteria']])
        chk_dt = [x for x in tb_dt if x[0] == pri]
        assert_equal(sum_str, chk_dt[0][1])

        self.step.genStep('Click apply button and verify successful message is showed.')
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep('Reopen MC window and verify all MC setting is right through checking web UI.')
        self.openMcWin(int(pri)/10)
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc(pri)
        assert_equal(sum_str, self.rest_mc)

    def getRestMc(self, pri):
        rest_data = self.page.parseRest(applianceGet(self.page.rest)['map1'])
        chk_dt = [x for x in rest_data if x[2] == pri]
        self.rest_mc = chk_dt[0][3]
        if self.rest_mc == 'Interface 5':
            self.rest_mc = 'Interface Data'
        elif self.rest_mc == 'Interface 4':
            self.rest_mc = 'Interface Voice'

    def openMcWin(self, pri=None):
        self.page.tb.select(row=pri, column=self.els['table cmn_match_criteria'], click=1)
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(('id', self.els['icon match_editor'])))
        div_section = self.page.be.icon(attr=self.els['icon match_editor'], comment='Match Criteria Dialog').loc
        expand_link = div_section.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == self.els['text others']: expand_link.click()
        self.set_ctn = self.page.be.text(ui_name=self.mc_name,section='Select Match Criteria').loc.find_element_by_xpath("..")
        self.input_ctn = self.set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')

    def test_securitypolicies_mc_interface(self):
        self.vxoaPolicyMcIpbTemp()

    def tearDown(self):
        try:
            self.step.genStep('Delete all policies.')
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


