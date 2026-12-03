import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_search
]
class TestDeploymentTabDetailsSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly in Deployment-details Report
    author: llei
    """
    def init(self):
        self.report = DeploymentTab(False)
        
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_details'])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
        
    def test_DeploymentTabDetailsSearch(self):
        self.reportSearchTemp()
