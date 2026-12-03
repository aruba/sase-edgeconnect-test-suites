import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_search
]
class TestDeploymentTabSummarySearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly in Deployment-summary Report
    author: llei
    """
    def init(self):
        self.report = DeploymentTab()
        
    def test_DeploymentTabSummarySearch(self):
        self.reportSearchTemp()
