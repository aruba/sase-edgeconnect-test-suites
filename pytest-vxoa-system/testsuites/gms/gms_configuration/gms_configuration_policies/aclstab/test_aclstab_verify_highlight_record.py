import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_AclstabVerifyHighlight
]
class TestAclstabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--ACL List.
    author: bdong
    """
    def init(self):
        self.report = ACLSTab()
        self.key_header = [self.report.el['table priority']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        cmd1 = 'access-list map1 20 permit matchstr any'
        cmd2 = 'access-list map1 30 permit matchstr any'
        self.sp_ses.execute(cmd1)
        self.sp_ses.execute(cmd2)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        self.sp_ses.execute('no access-list map1')
        self.sp_ses.close()

    def test_AclstabVerifyHighlight(self):
        self.reportEditHighlightTemp()
