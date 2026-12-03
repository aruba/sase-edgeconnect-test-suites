import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_auto_optimize_with_max_tcp_mss_value_1000
]
class TestTcpVerifyAutoOptimizeTcpMss1000(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31998
    Verify TCP MSS clamping with Auto Opt
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "1000"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.step.genStep("Delete existing route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])

    def after(self):
        pass

    def test_tcpmss_verify_auto_optimize_with_max_tcp_mss_value_1000(self):
        self.SystemVxoaMaxTCPMSSTemp()