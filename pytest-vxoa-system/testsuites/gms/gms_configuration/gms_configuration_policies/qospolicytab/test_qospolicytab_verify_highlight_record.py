import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_QospolicytabVerifyHighlight
]
class TestQospolicytabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--Qos policy.
    author: bdong
    """
    def init(self):
        self.report = QosTab()
        self.key_header = [self.report.el['table priority']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        cmd1 = 'qos-map map1 20 match matchstr any'
        cmd2 = 'qos-map map1 20 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan'
        self.sp_ses.execute(cmd1)
        self.sp_ses.execute(cmd2)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        self.sp_ses.execute('no qos-map map1 20')
        self.sp_ses.close()

    def test_QospolicytabVerifyHighlight(self):
        self.reportEditHighlightTemp()
