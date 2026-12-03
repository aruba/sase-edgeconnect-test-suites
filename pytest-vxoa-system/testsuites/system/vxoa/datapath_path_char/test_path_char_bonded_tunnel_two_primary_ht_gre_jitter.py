import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelTwoPrimaryHtGreJitter
]
class TestBondedTunnelTwoPrimaryHtGreJitter(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45903: Create a bonded tunnel with two primary links in HT mode with gre and intrduce jitter in one link,verify pathchar-state for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "primay_ht_jitter"
        self.delay_jitter_loss ="0 50 0"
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

    def test_BondedTunnelTwoPrimaryHtGreJitter(self):
        self.systemVxoaPathCharTemp()