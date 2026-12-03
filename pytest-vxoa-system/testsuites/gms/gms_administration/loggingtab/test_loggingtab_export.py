import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.TestLoggingTabExport
]
class TestLoggingTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify that Export function works well
    author:tzhao
    """
    def init(self):
        self.report = LoggingTab()
        self.file_name = self.drive_data['report_name'][0]
        
    def test_LoggingTabExport(self):
        self.reportExportTemp()
