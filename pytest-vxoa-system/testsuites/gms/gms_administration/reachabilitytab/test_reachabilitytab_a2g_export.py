import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_a2g_export
]
class TestReachabilitytabAppliancetoGMSsExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button in Reachability 'Appliance to GMSs' Report.
    author: rwei
    """
    def init(self):
        self.report = ReachabilityTab(False)
        self.file_name = 'reachability-Appliance-%m-%d-%Y.csv'
        self.file_title = 'Appliance to Orchestrator Report'
        self.columns = ([], False)
        
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_app2gms'])
        self.report.be.button(ui_name=self.report.el['button def_app2gms']).click(1)
        
    def test_ReachabilitytabAppliancetoGMSsExport(self):
        self.reportExportTemp()
