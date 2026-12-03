import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_template_link
]
class TestSslCertsTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Ssl Certs Tab can navigate to the target page.
    author: rwei
    """
    def init(self):
        self.report = SslCertsTab()
        self.temp = self.tg.el['link tn_sslcerts']
        
    def test_SslCertsTabTemplateLink(self):
        self.reportTemplateLinkTemp()
