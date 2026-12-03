import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_max_tcp_mss_value_default_9000
]
class TestTcpVerifyTcpMssDefault9000(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31968
    Verify Max TCP MSS is 9000 by default.
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = None
        self.sp2_max_tcp_mss = None
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True
        self.reboot_required = False
        self.skip_errors = True
        self.isBoost = False

    def test_tcpmss_verify_max_tcp_mss_value_default_9000(self):
        self.SystemVxoaMaxTCPMSSTemp()