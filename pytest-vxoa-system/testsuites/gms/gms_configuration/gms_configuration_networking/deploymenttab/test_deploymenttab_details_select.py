import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_select
]
class TestDeploymentTabDetailsSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Deployment-details Report is displayed correctly when selecting different appliances.
    author: llei
    """
    def init(self):
        self.report = DeploymentTab(False)
        
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_details'])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
        
    def test_DeploymentTabDetailsSelect(self):
        self.reportSelAppliancesTemp()
