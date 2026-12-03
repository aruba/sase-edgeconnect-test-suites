import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_g2a_search
]
class TestReachabilitytabGMStoAppliancesSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly in Reachability 'GMS to Appliances' Report.
    author: rwei
    """
    def init(self):
        self.report = ReachabilityTab()
        
    def test_ReachabilitytabGMStoAppliancesSearch(self):
        self.reportSearchTemp()
