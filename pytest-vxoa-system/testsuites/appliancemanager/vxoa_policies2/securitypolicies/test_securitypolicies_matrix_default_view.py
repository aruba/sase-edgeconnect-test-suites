import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_matrix_default_view
]
class TestSecuritypoliciesMatrixDefaultView(unittest.TestCase):
    """
    VXOA-45008: [VXOA-Configuration-Security Policies] Verify the default view of the matrix view of the Security Policies page
    author: jlin
    """

    def verifyApplyCancelButtons(self):
        self.step.genInfo("Verify '%s' is displayed." % self.common_el['button apply'])
        assert_true(self.page.be.button(ui_name=self.common_el['button apply']).is_displayed())
        self.step.genInfo("Verify '%s' is disabled." % self.common_el['button apply'])
        assert_false(self.page.be.button(ui_name=self.common_el['button apply']).is_enabled())
        self.step.genInfo("Verify '%s' is displayed." % self.common_el['button cancel'])
        assert_true(self.page.be.button(ui_name=self.common_el['button cancel']).is_displayed())
        self.step.genInfo("Verify '%s' is disabled." % self.common_el['button cancel'])
        assert_false(self.page.be.button(ui_name=self.common_el['button cancel']).is_enabled())

    def verifyDefaultElements(self):
        for key, val in list(self.page.be.dict_filter(self.page.el, self.def_keys).items()):
            if val in [self.common_el['button apply'], self.common_el['button cancel']]: continue
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val).is_displayed())
            if val in self.exp_btn_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val, "enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(self.page.be.button(ui_name=val).is_enabled() == self.exp_btn_status[val])

    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = sorted(self.page.be.dict_filter(self.page.el).values())
        act_hdr = sorted([x for x in self.page.tb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr, act_hdr))
        assert_equal(exp_hdr, act_hdr)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.common_el = self.page.be.el['common_element']
        self.def_keys = ['text m_', 'button def_matrix_view', 'button def_table_view']
        self.exp_btn_status = {self.page.el['button def_apply']: False, self.page.el['button def_cancel']: False}

    def test_securitypolicies_matrix_default_view(self):

        self.step.genStep("Verify the title is '%s'." % self.page.el['text title'])
        assert_true(self.page.el['text title'] in self.page.be.icon(attr=self.common_el['icon main_content_title']).text)

        self.step.genStep("Verify all elements are displayed.")
        self.verifyApplyCancelButtons()
        self.verifyDefaultElements()

        self.step.genStep("Verify help content can be expanded.")
        self.page.be.text(ui_name=self.common_el['text help'], comment='Help link').click()
        assert_true(self.page.be.icon(attr=self.common_el['icon help_content'], comment='Help content').is_displayed())
        self.step.genStep("Verify help content can be collapsed.")
        self.page.be.text(ui_name=self.common_el['text help'], comment='Help link').click()
        assert_false(self.page.be.icon(attr=self.common_el['icon help_content'], comment='Help content').is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
