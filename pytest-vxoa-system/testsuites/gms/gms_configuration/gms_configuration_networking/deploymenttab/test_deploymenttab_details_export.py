import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_export
]
class TestDeploymentTabDetailsExport(ReportExportTemp,unittest.TestCase):
    """
    Verify "Export" field can filter correctly in Deployment-details Report
    author: llei
    """
    def init(self):
        self.report = DeploymentTab(False)
        self.file_name = 'deploymentReport-detailsView-%m-%d-%Y.csv'
        self.file_title = 'Deployment Report'
        self.columns = ([self.report.el['table edit']], False)
        
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_details'])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
        
    def test_DeploymentTabDetailsExport(self):
        self.reportExportTemp()
    
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.exp_data:
            while True:
                if 'Yes' in data: data[data.index('Yes')] = 'true'
                elif "No" in data: data[data.index("No")] = 'false'
                else: break
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
