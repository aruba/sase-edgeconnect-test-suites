import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelstabVerifyHighlight
]
class TestTunnelstabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        self.key_header = [self.report.el['table tunnel_name']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        self.sp_ses = ApplianceSession(self.sp)
        self.tunnel_name = genRandomChar('alphabet', 8)
        local_ip = re.match('.*system mode bridge ip (\S+) /24', self.sp['init_script'], re.S).group(1)
        crt_tun = 'interface tunnel {} create {} {} 32 auto gre'.format(self.tunnel_name, local_ip, genIpAddr(1)[0])
        self.sp_ses.execute(crt_tun)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        self.sp_ses.execute('no interface tunnel {}'.format(self.tunnel_name))
        self.sp_ses.close()

    def test_TunnelstabVerifyHighlight(self):
        self.reportEditHighlightTemp()
