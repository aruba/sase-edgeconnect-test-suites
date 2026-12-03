import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_NatpolicytabVerifyHighlight
]
class TestNatpolicytabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--NAT Policy.
    author: bdong
    """
    def init(self):
        self.report = NatpolicyTab(False)
        self.key_header = [self.report.el['table priority']]

    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_advanced']).click()

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        cmd1 = 'nat-map map1 20 match matchstr application:any,dscp:any,protocol:ip,vlan:any,src_ip:0.0.0.0/0,dst_ip:0.0.0.0/0'
        cmd2 = 'nat-map map1 20 set nat-type no-nat direction none nat-ip auto fallback disable'
        self.sp_ses.execute(cmd1)
        self.sp_ses.execute(cmd2)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        self.sp_ses.execute('no nat-map map1 20')
        self.sp_ses.close()

    def test_NatpolicytabVerifyHighlight(self):
        self.reportEditHighlightTemp()
