import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_passthrough_unshaped_with_max_tcp_mss_value_1000
]
class TestTcpVerifyPassthroughShapedTcpMss1000(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31995
    Verify TCP MSS clamping with Pass Through unshaped
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "1000"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.configPassthroughRoutePolicy(type='unshaped')

    def after(self):
        self.removeRoutePolicies()

    def test_tcpmss_verify_passthrough_unshaped_with_max_tcp_mss_value_1000(self):
        self.SystemVxoaMaxTCPMSSTemp()