import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_g2a_select_appliances
]
class TestReachabilitytabGMStoAppliancesSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Reachability 'GMS to Appliances' Report is displayed correctly when selecting different appliances.
    author: rwei
    """
    def init(self):
        self.report = ReachabilityTab()
        
    def test_ReachabilitytabGMStoAppliancesSelect(self):
        self.reportSelAppliancesTemp()
