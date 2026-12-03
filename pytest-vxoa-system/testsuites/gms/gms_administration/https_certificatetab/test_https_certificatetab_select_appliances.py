import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_https_certificatetab_select_appliances
]
class TestHTTPSCertificateTabSelectAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    GMS-10341: Verify HTTPS Certificate report is displayed correctly when selecting different appliances.
    author: yizhang 
    """
    def init(self):
        self.report = HTTPSCertificateTab()
        
    def test_HTTPSCertificateTabSelectAppliances(self):
        self.reportSelAppliancesTemp(config_req=False)
