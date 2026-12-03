import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_https_certificate_tab_template_link
]
class TestHTTPSCertificateTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    GMS-10342: Verify hyper link on HTTPS Certificate tab can navigate to the target page.
    author: yizhang 
    """
    def init(self):
        self.report = HTTPSCertificateTab()
        self.temp = self.tg.el['link tn_https_certificate']

    def test_HTTPSCertificateTabTemplateLink(self):
        self.reportTemplateLinkTemp()
