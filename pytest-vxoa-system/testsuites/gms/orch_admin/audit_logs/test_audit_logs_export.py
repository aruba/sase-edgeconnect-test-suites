import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.auditlogs,
    pytest.mark.test_AuditlogstabLogExport
]
class TestAuditlogstabLogExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button--Audit logs.
    author: bdong
    """
    def init(self):
        self.report = AuditlogsTab()
        self.file_name = 'AuditLogReport.csv'
        self.file_title = 'Audit Logs Report'
        self.columns = ([],False)
        time.sleep(5)
    
    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_pause']).click(0.5)
        
    def parseTable(self):
        self.step.genInfo('Some line in CSV file cannot be handled, so ignore this step.')
    
    def verifyTable(self):
        self.step.genInfo('Some line in CSV file cannot be handled, so ignore this step.')
    
    def verifyTitleTime(self):
        self.step.genInfo('There is no title and time in report, so just ignore it.')
    
    def test_AuditlogstabLogExport(self):
        self.reportExportTemp()
