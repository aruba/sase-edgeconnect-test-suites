import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_export
]
class TestOptimizationTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: rwei
    """
    def init(self):
        self.report = OptimizationTab()
        self.file_name = 'optMapsReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table edit'],self.report.el['table tcp_detail']], False)
        
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.exp_data:
            data[3] = data[3].replace('  ', ' ')
            while True:
                if 'Yes' in data: data[data.index('Yes')] = 'true'
                elif 'No' in data: data[data.index('No')] = 'false'
                else: break
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
    def test_OptimizationTabExport(self):
        self.reportExportTemp()
