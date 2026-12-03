import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_https_certificatetab_search
]
class TestHTTPSCertificateTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    GMS-10343: Verify "Search" field can filter correctly.
    author: yizhang 
    """
    def init(self):
        self.report = HTTPSCertificateTab()
        
    def test_HTTPSCertificateTabSearch(self):
        self.reportSearchTemp(config_req=False)
