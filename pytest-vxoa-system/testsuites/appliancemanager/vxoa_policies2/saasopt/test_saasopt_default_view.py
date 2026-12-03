import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_default_view
]
class TestSaasOptDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of SaaS Optimization
    author: xjiang
    """
    def init(self):
        self.page = SaasOpt()
        self.exp_btn_status = {self.page.el['button def_apply']:False,
                               self.page.el['button def_cancel']:False,
                               self.page.el['button def_gen_csr']:True}
        self.help_section = self.page.be.icon(attr=self.page.el['icon saas_container']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content'], attr_partial = False).xpath
        self.target_url = {self.page.el['link widget_monitoring']:self.drive_data['monitoring_saasopt_url'][0]}

    def el_is_displayed(self):
        self.step.genInfo('Verify page title is displayed')
        assert_true(self.page.el['text title'] in self.page.be.icon(attr=self.page.el['icon saas_container'], ignore_hidden = True).text)
        for key,val in self.page.be.dict_filter(self.page.el,['checkbox def_', 'radiobutton def_', 'inputbox def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            if key.split()[0] == "radiobutton":
                tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, ignore_hidden=True, axes="preceding-sibling")
            else:
                tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, ignore_hidden=True)
            assert_true(tgt_el.is_displayed())

        self.step.genInfo("Verify Built-in CA Download button is displayed")
        assert_true(self.page.be.button(ui_name = self.page.el['button builtin_ca_download'], section=self.page.el['radiobutton def_builtin_ca']).is_displayed())

        self.step.genInfo("Verify Custom CA Download button is displayed")
        assert_true(self.page.be.button(ui_name = self.page.el['button custom_ca_download'], section=self.page.el['button def_upload_replace']).is_displayed())

    def test_saasopt_default_view(self):
        self.vxoaDefaultViewTemp()
