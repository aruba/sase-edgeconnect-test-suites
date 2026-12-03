import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelTwoPrimaryHeUdpLossLatencyJitterFastfailThreshold
]
class TestBondedTunnelTwoPrimaryHeUdpLossLatencyJitterFastfailThreshold(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45888: Create a bonded tunnel with two primary links in HE mode with udp, and introduce loss and latency and jitter in one link, verify fastfail thresholds
    author: shchen
    """

    def init(self):
        self.bonding_policy = 4
        self.overlay_name = "primay_he_lljft"
        self.delay_jitter_loss = "20 60 50"
        self.ratio_low = 4
        self.ratio_high = 20


    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to udp and settings thresholds")
        self.startOverlayManager(mode="udp")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.sendIperfTraffic()
        self.step.genStep("Verify fastfail on appliance fastfail will changed, but won't work")
        self.verifyPathchar(self.spsessions[0], veriType='fastfail')


    def test_BondedTunnelTwoPrimaryHeUdpLossLatencyJitterFastfailThreshold(self):
        self.systemVxoaPathCharTemp()
