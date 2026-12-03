import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_selecting_different_appliances
]
class TestAuthenticationReportSelectingDifferentAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify authentication view of 'Auth RADIUS TACACS' tab is displayed correctly when selecting different appliances.
    author: wchen
    """
    def init(self):
        self.report = AuthTab()
        
    def test_authenticationReportSelectingDifferentAppliances(self):
        self.reportSelAppliancesTemp()
