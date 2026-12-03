import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_search
]
class TestNetFlowTabSearch(ReportSearchTemp, unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: rwei
    """
    def init(self):
        self.report = NetFlowTab()
    
    def test_NetFlowTabSearch(self):
        self.reportSearchTemp()
