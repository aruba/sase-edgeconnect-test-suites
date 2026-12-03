import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_export
]
class TestNatPolicyTabAdvancedExport(ReportExportTemp,unittest.TestCase):
    """
    sel-1303:Verify the button 'Export' can work well on Advanced page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(False)
        self.file_name = 'natMapsReport-basicView-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table edit']], False)

    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.exp_data:
            while True:
                if 'Yes' in data: data[data.index('Yes')] = 'ture'
                elif 'No' in data: data[data.index('No')] = 'false'
                else: break
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
    def test_NatPolicyTabAdvancedExport(self):
        self.reportExportTemp()
