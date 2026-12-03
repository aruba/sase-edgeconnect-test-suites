import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_wanemu_with_very_low_mtu
]
class TestTcpmssVerifyWanemuwithVeryLowMTU(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31982
    Set wanem MTU to very low and verify TCP MSS clamping
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "1000"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.configureWanemMTU("1")

    def after(self):
        self.configureWanemMTU("1500")

    def test_tcpmss_verify_wanemu_with_very_low_mtu(self):
        self.SystemVxoaMaxTCPMSSTemp()