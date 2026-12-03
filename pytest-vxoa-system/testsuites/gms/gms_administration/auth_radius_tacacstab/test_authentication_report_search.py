import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_search
]
class TestAuthenticationReportSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: wchen
    """
    def init(self):
        self.report = AuthTab()
        
    def test_authenticationReportSearch(self):
        self.reportSearchTemp()
