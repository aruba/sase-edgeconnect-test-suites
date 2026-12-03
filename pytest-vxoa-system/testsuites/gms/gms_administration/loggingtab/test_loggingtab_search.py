import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.TestLoggingTabSearch
]
class TestLoggningTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify that Search function works well
    author:tzhao
    """
    def init(self):
        self.report = LoggingTab()
        
    def test_LoggningTabSearch(self):
        self.reportSearchTemp()
