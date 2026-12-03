import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_select
]
class TestDeploymentTabSummarySelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Deployment-summary Report is displayed correctly when selecting different appliances.
    author: llei
    """
    def init(self):
        self.report = DeploymentTab()
        
    def test_DeploymentTabSummarySelect(self):
        self.reportSelAppliancesTemp()
