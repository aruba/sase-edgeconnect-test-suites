import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_export
]
class TestDeploymentTabSummaryExport(ReportExportTemp,unittest.TestCase):
    """
    Verify "Export" field can filter correctly in Deployment-summary Report
    author: llei
    """
    def init(self):
        self.report = DeploymentTab()
        self.file_name = 'deploymentReport-summaryView-%m-%d-%Y.csv'
        self.file_title = 'Deployment Report'
        self.columns = ([self.report.el['table edit'],self.report.el['table s_details']], False)
        
    def test_DeploymentTabSummaryExport(self):
        self.reportExportTemp()
