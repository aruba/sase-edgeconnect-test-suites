import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_mini,
    pytest.mark.test_tcpmss_verify_max_tcp_mss_value_1000_800_with_boost_enabled
]
class TestTcpVerifyTcpMssLocal1000Remote800WithBoostEnable(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31978
    Verify Max TCP clamping with boost enabled.
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.setBoostBandwidth('4000', 'enable')

    def test_tcpmss_verify_max_tcp_mss_value_1000_800_with_boost_enabled(self):
        self.SystemVxoaMaxTCPMSSTemp()