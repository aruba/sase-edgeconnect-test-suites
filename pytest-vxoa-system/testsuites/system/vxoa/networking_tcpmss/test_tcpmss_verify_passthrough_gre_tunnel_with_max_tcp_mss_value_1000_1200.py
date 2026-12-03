import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_passthrough_no_encap_tunnel_with_max_tcp_mss_value_1000_1200
]
class TestTcpVerifyPassthroughGreTunnelTcpMssLocal1000Remote1200(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31991
    Set Max TCP MSS = 1000, Remote side Max TCP MSS = 1200, verify with Passthrough GRE tunnel,
    verify mss value should be 1000.
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "1200"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        deleteTunnel(self.spsessions)
        createPtTunnels(self.spsessions, mode='gre')
        self.configPassthroughRoutePolicy()
        self.verifyTunnelStatus()

    def after(self):
        for sess in self.spsessions:
            deleteRoutePolicies(sess)
        resetTunnel()

    def test_tcpmss_verify_passthrough_no_encap_tunnel_with_max_tcp_mss_value_1000_1200(self):
        self.SystemVxoaMaxTCPMSSTemp()