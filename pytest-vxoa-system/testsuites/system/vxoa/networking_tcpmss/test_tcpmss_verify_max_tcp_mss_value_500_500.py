import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss,
    pytest.mark.networking_tcpmss_mini,
    pytest.mark.test_tcpmss_verify_max_tcp_mss_value_500_500
]
class TestTcpVerifyTcpMssLocal500Remote500(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31967:
    Verify Max TCP MSS value greater than or equal to 500, test value 500 on both sp1 and sp2
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "500"
        self.sp2_max_tcp_mss = "500"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def test_tcpmss_verify_max_tcp_mss_value_500_500(self):
        self.SystemVxoaMaxTCPMSSTemp()