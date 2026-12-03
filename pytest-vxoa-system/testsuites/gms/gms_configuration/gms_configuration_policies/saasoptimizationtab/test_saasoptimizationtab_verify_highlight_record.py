import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_SaasoptimizationtabVerifyHighlight
]
class TestSaasoptimizationtabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--saas optimization tab.
    author: bdong
    """
    def init(self):
        self.report = SaasoptimizationTab()
        self.key_header = [self.report.el['table application_name']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        self.sp_ses.execute('saas enable')

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        self.sp_ses.execute('saas disable')
        self.sp_ses.close()

    def test_SaasoptimizationtabVerifyHighlight(self):
        self.reportEditHighlightTemp()
