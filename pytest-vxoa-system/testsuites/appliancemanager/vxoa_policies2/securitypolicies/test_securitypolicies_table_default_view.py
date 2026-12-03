import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_table_default_view
]
class TestSecuritypoliciesTableDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    VXOA-45009: [VXOA-Configuration-Security Policies] Verify the default view of the table view of the Security Policies page
    author: jlin
    """

    def init(self):
        self.page = ConfSecurityPolicies()
        self.exp_btn_status = {self.page.el['button def_refresh']: True, self.page.el['button def_add_rule']: True, self.page.el['button def_table_view']: True, self.page.el['button def_matrix_view']: True}
        self.el_section = self.page.el['text title']

    def before(self):
        self.step.genInfo("Click the table view button")
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()

    def get_table_header(self):
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table def_']).values())]
        if [x for x in self.exp_hdrs if x]:
            self.act_hdrs = [[x for x in self.page.tb.header if x]]

    def verify_button_link_text_status(self):
        for key,val in self.page.be.dict_filter(self.page.el,['button def_refresh', 'button def_add_rule', 'button def_table_view', 'button def_matrix_view']).items():
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(tgt_el.is_displayed())
            self.step.genInfo("Verify '%s' is displayed." % val)
            if val in self.exp_btn_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(tgt_el.is_enabled() == self.exp_btn_status[val])

    def test_securitypolicies_table_default_view(self):
        self.vxoaDefaultViewTemp()


