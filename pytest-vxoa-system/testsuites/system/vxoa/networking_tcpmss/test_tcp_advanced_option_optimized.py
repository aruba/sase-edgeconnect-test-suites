import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcp_advanced_option_optimized
]
class TestTCPAdvancedOptionOptimized(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31980
    Verify Max TCP clamping with TCP advanced option optimized
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.configOptMapTcpAdvancedOption("optimized")

    def after(self):
        self.removeOptMapTcpAdvancedOption()

    def test_tcp_advanced_option_optimized(self):
        self.SystemVxoaMaxTCPMSSTemp()
