import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.TestTcpClampingWithTcpNonAccelerated
]
class TestTcpClampingWithTcpNonAccelerated(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31997:Verify TCP MSS clamping with TCP non-accelerated.Appliance does not have boost license
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "1500"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def test_TestTcpClampingWithTcpNonAccelerated(self):
        self.SystemVxoaMaxTCPMSSTemp()
