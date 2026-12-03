import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.TestTCAtabSelect
]
class TestTCAtabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify TCA report is displayed correctly when selecting different appliances.
    author: yizhang
    """
    def init(self):
        self.report = TCATab()
        
    def test_TCAtabSelect(self):
        self.reportSelAppliancesTemp()
