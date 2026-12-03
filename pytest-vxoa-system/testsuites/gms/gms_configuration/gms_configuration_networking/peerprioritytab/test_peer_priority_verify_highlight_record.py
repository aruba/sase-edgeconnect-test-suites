import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.PeerPrioritytab,
    pytest.mark.test_PeerPrioritytabVerifyHighlight
]
class TestPeerPrioritytabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--Peer Priority.
    author: bdong
    """
    def init(self):
        self.report = PeerPrioritytab()
        self.key_header = [self.report.el['table peer_name']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        self.name1 = genRandomChar('alphabet', 8)
        self.name2 = genRandomChar('alphabet', 8)
        subnet_pattern = 'system peer-list {}'
        self.sp_ses.execute(subnet_pattern.format(self.name1) + ' 1')
        self.sp_ses.execute(subnet_pattern.format(self.name2) + ' 2')

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        subnet_pattern = 'no system peer-list {}'
        self.sp_ses.execute(subnet_pattern.format(self.name1))
        self.sp_ses.execute(subnet_pattern.format(self.name2))
        self.sp_ses.close()

    def test_PeerPrioritytabVerifyHighlight(self):
        self.reportEditHighlightTemp()
