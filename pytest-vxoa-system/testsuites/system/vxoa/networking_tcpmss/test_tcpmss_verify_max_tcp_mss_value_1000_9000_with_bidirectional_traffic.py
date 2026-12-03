import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_max_tcp_mss_value_1000_9000_with_bidirectional_traffic
]
class TestTcpVerifyTcpMssLocal1000Remote9000WithBidirectionalTraffic(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31974
    Set Max TCP MSS = 1000, Remote side Max TCP MSS = 9000, start bidirectional traffic, verify mss value should be 1000.
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "9000"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True
        self.bidirectional_traffic = True

    def test_tcpmss_verify_max_tcp_mss_value_1000_9000_with_bidirectional_traffic(self):
        self.SystemVxoaMaxTCPMSSTemp()