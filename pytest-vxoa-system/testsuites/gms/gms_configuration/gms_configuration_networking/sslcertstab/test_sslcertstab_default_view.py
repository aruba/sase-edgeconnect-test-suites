import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_default_view,
    pytest.mark.sanity_test
]
class TestSslCertsTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Ssl Certs Tab
    author: rwei
    """
    def init(self):
        self.report = SslCertsTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_SslCertsTabDefaultView(self):
        self.reportDefaultViewTemp()
