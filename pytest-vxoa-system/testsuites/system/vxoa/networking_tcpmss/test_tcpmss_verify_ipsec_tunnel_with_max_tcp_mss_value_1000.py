import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss,
    pytest.mark.networking_tcpmss_mini,
    pytest.mark.test_tcpmss_verify_ipsec_tunnel_with_max_tcp_mss_value_1000
]
class TestTcpVerifyIpsecTunnelTcpMss1000(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31969:
    Set Max TCP MSS = 1000, verify UDP tunnel traffic is clamped to mss = 1000
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "1000"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.enableLocalSubnets()
        self.createTunnels('udp')
        self.verifyTunnelStatus()

    def after(self):
        resetTunnel()

    def test_tcpmss_verify_ipsec_tunnel_with_max_tcp_mss_value_1000(self):
        self.SystemVxoaMaxTCPMSSTemp()