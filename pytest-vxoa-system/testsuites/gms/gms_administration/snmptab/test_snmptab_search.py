import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.TestSNMPTabSearch
]
class TestSNMPTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author:yizhang
    """
    def init(self):
        self.report = SNMPTab()
        
    def test_SNMPTabSearch(self):
        self.reportSearchTemp()
