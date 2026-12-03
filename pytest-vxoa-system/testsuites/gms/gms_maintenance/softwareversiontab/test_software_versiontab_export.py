import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.softwareversiontab,
    pytest.mark.softwareversionTC_06
]
class TestSoftwareVersionReportExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: yizhang
    """
    def init(self):
        self.report = SoftwareVersionTab()
        self.file_name = 'softwareVersionsReport-%m-%d-%Y.csv'
        self.file_title = 'Software Versions Report'
        self.columns = ([],False)
          
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        
        for data in self.act_data:
            while True:
                if 'true' in data: data[data.index('true')] = 'Yes'
                elif 'false' in data: data[data.index('false')] = 'No'
                else: break
       
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))      
    
    def test_SoftwareVersionReportExport(self):
        self.reportExportTemp()
