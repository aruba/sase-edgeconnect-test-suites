import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_mc_ip_subnet
]
class TestSecuritypoliciesMcIpSubnet(VxoaPolicyMcIpSubnetTemp, unittest.TestCase):
    """
    VXOA-45030: [VXOA-Configuration-Security Policies] Verify all operation about "Geo Location" in window "Match Criteria" works well.
    author: jlin
    """

    def init(self):
        self.page = ConfSecurityPolicies()

    def before(self):
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()

    def getRestMc(self):
        rest_data = self.page.parseRest(applianceGet(self.page.rest)['map1'])
        self.rest_mc = rest_data[0][3]

    def openMcWin(self):
        self.page.tb.select(row=1, column=self.els['table cmn_match_criteria'], click=1)
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(('id', self.els['icon match_editor'])))
        div_section = self.page.be.icon(attr=self.els['icon match_editor'], comment='Match Criteria Dialog').loc
        expand_link = div_section.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == self.els['text others']: expand_link.click()
        self.set_ctn = self.page.be.text(ui_name=self.mc_name).loc.find_element_by_xpath("..")
        self.input_ctn = self.set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')

    def verifyForSave(self):
        self.step.genStep('Verify summary text is right.')
        assert_equal(self.sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()

        self.step.genStep('Verify field of "{}" for this rule is right.'.format(self.els['table cmn_match_criteria']))
        assert_equal(self.sum_str, self.page.tb.data(self.els['table cmn_match_criteria'])[0][0])

        self.step.genStep('Click apply button and verify successful message is showed.')
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep('Reopen MC window and verify all MC setting is right through checking web UI.')
        self.openMcWin()
        assert_equal(self.sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        cb = self.page.be.checkbox(section=self.set_ctn)
        if self.sum_str == self.org_summary:
            self.step.genStep("Verify check box for %s is unchecked since source/dest ip subnets match all IPs." % self.mc_name)
            assert_false(cb.value)
            self.step.genStep("Re-check the checkbox.")
            cb.set(True)
        else:
            self.step.genStep("Verify check box for %s is checked." % self.mc_name)
            assert_true(cb.value)

        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc()
        assert_equal(self.sum_str, self.rest_mc)

    def test_securitypolicies_mc_ip_subnet(self):
        self.vxoaPolicyMcIpSubnetTemp()
