import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_tg_with_9000_mtu
]
class TestTcpmssVerifyTgwith9000MTU(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31983
    Set LAN side TG MTU to 9000 and verify TCP MSS clamping
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = None
        self.sp2_max_tcp_mss = None
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.configureTgMTU("9000")

    def after(self):
        self.configureTgMTU("1500")

    def test_tcpmss_verify_tg_with_9000_mtu(self):
        self.SystemVxoaMaxTCPMSSTemp()