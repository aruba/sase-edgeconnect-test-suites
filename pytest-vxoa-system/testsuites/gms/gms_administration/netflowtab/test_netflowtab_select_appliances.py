import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_select_appliances
]
class TestNetFlowTabSelectAppliances(ReportSelAppliancesTemp, unittest.TestCase):
    """
    Verify NetFlow report is displayed correctly when selecting different appliances.
    author: rwei
    """
    def init(self):
        self.report = NetFlowTab()
        
    def test_NetFlowTabSelectAppliances(self):
        self.reportSelAppliancesTemp()
