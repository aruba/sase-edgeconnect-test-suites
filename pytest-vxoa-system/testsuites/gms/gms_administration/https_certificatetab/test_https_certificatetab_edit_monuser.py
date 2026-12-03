import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_https_certificatetab_edit_monuser
]
class TestHTTPSCertificateTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in https_certificate tab
    author: zzhou
    """
    def init(self):
        self.report = HTTPSCertificateTab()
        
    def test_HTTPSCertificateTabEditMonuser(self):
        self.reportEditMonUserTemp()
