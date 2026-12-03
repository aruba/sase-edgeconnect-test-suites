import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_tcp_accelerated_disabled
]
class TestTCPVerifyTcpAcceleratedDisabled(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31997
    Verify TCP MSS clamping with TCP non-accelerated
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True
        self.priority1 = self.drive_data['priority'][0]
        self.priority2 = self.drive_data['priority'][2]

    def before(self):
        self.configOptPolicy(tcp_acc='disable')

    def after(self):
        self.removeOptMapTcpAdvancedOption()

    def test_tcpmss_verify_tcp_accelerated_disabled(self):
        self.SystemVxoaMaxTCPMSSTemp()
