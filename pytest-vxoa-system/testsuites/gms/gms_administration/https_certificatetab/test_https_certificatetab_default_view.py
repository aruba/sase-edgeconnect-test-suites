import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_https_certificatetab_default_view,
    pytest.mark.sanity_test
]
class TestHTTPSCertificateTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    GMS-10327: Verify default view of tab HTTPS Certificate
    author: yizhang
    """
    def init(self):
        self.report = HTTPSCertificateTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_HTTPSCertificateTabDefaultView(self):
        self.reportDefaultViewTemp()
