import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.TestLoggingTabSelectingAppliances
]
class TestLoggningTabSelectingAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Logging report is displayed correctly when selecting different appliances.
    author:tzhao
    """
    def init(self):
        self.report = LoggingTab()
        
    def test_LoggningTabSelectingAppliances(self):
        self.reportSelAppliancesTemp()
