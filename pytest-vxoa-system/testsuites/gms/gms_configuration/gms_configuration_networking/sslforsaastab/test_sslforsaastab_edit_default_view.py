import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_edit_default_view
]
class TestSslforsaasTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "SSL for SaaS"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = SslforsaasTab()
        self.report.vel = self.report.be.el['vxoa_conf_saasopt']
        self.def_keys = ['button def_', 'text issuer', 'text issue_to', 'text def_view']
        self.exp_btn_status = {self.report.vel['button def_regenerate']:True, self.report.vel['button def_upload_replace']:False, self.report.vel['button def_delete']:False, self.report.vel['button def_gen_csr']:True}
        
    def extra(self):
        self.title = self.report.vel['text def_ssl_sec_title']
    
    def verifyTable(self):
        pass
    
    def after(self):
        bdl = self.report.be.button(ui_name = self.report.vel['button builtin_ca_download'], section=self.report.vel['radiobutton def_builtin_ca'])
        cdl = self.report.be.button(ui_name = self.report.vel['button custom_ca_download'], section=self.report.vel['button def_upload_replace'])
        assert_true(bdl.is_displayed() and bdl.is_enabled())
        assert_true(cdl.is_displayed() and not cdl.is_enabled())
    
    def test_SslforsaasTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
