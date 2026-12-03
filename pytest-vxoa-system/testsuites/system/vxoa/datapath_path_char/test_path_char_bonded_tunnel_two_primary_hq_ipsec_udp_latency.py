import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelTwoPrimaryHqIpsecUdpLatency
]
class TestBondedTunnelTwoPrimaryHqIpsecUdpLatency(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45890: Create a bonded tunnel with two primary links in HQ mode with ipsec-udp and introduce latency in one link,verify pathchar-state for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "pri_hq_latency"
        self.delay_jitter_loss = "50 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to ipsec_udp")
        self.startOverlayManager(mode="ipsec_udp")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_BondedTunnelTwoPrimaryHqIpsecUdpLatency(self):
        self.systemVxoaPathCharTemp()
