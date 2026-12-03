import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_edit_monuser
]
class TestDeploymentTabSummaryEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in deployment-summary Report
    author: zzhou
    """
    def init(self):
        self.report = DeploymentTab()
        
    def before(self):
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_summary'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_summary']).loc.get_attribute('class'))
    
    def test_deploymentTabSummaryEditMonuser(self):
        self.reportEditMonUserTemp()
