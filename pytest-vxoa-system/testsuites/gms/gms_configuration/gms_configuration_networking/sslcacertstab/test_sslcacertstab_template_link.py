import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstab_template_link
]
class TestSslcaCertsTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on Ssl Certs Tab can navigate to the target page.
    author: zzhou
    """
    def init(self):
        self.report = SslCaCertsTab()
        self.temp = self.tg.el['link tn_sslcacerts']
        
    def test_SslcaCertsTabTemplateLink(self):
        self.reportTemplateLinkTemp()
