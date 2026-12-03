import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_g2a_export
]
class TestReachabilitytabGMStoAppliancesExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button in Reachability 'GMS to Appliances' Report.
    author: rwei
    """
    def init(self):
        self.report = ReachabilityTab()
        self.file_name = 'reachability-Orchestrator-%m-%d-%Y.csv'
        self.file_title = 'Orchestrator to Appliance Report'
        self.columns = ([''], False)
        
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
    def test_ReachabilitytabGMStoAppliancesExport(self):
        self.reportExportTemp()
