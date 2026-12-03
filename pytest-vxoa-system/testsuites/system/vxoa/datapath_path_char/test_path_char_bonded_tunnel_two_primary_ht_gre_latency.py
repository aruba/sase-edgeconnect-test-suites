import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelTwoPrimaryHtGreLatency
]
class TestBondedTunnelTwoPrimaryHtGreLatency(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45891: Create a bonded tunnel with two primary links in HT mode with gre and intrduce latency in one link,verify pathchar-state for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "pri_ht_latency"
        self.delay_jitter_loss = "50 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to gre")
        self.startOverlayManager(mode="gre")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_BondedTunnelTwoPrimaryHtGreLatency(self):
        self.systemVxoaPathCharTemp()

