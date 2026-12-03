import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_UDAtabVerifyHighlight
]
class TestUDAtabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--UDA.
    author: bdong
    """
    def init(self):
        self.report = UDATab()
        self.key_header = [self.report.el['table priority']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        cmd1 = 'application 10 app10 protocol ip src-ip any-ipv4 src-port any dst-ip any-ipv4 dst-port any dscp any vlan any'
        cmd2 = 'application 20 app20 protocol ip src-ip any-ipv4 src-port any dst-ip any-ipv4 dst-port any dscp any vlan any'
        self.sp_ses.execute(cmd1)
        self.sp_ses.execute(cmd2)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        self.sp_ses.execute('no application 10')
        self.sp_ses.execute('no application 20')
        self.sp_ses.close()

    def test_UDAtabVerifyHighlight(self):
        self.reportEditHighlightTemp()
