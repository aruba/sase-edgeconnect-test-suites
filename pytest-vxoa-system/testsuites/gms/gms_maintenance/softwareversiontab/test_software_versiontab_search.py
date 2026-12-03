import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.softwareversiontab,
    pytest.mark.softwareversionTC_01
]
class TestSoftwareVersionReportSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: wchen
    """
    def init(self):
        self.report = SoftwareVersionTab()
        
    def test_softwareversionReportSearch(self):
        self.reportSearchTemp()
