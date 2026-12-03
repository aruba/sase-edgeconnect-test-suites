import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_search
]
class TestDateTimeTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: rwei
    """
    def init(self):
        self.report = DateTimeTab()
        
    def test_DateTimeTabSearch(self):
        self.reportSearchTemp()
