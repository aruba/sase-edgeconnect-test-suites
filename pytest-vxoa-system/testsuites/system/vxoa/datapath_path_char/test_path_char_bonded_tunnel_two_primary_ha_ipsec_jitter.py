import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelTwoPrimaryHaIpsecJitter
]
class TestBondedTunnelTwoPrimaryHaIpsecJitter(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45901: Create a bonded tunnel with two primary links in HA mode with ipsec and introduce jitter in one link, verify the pathchar stats for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "primay_ha_jitter"
        self.delay_jitter_loss ="0 50 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to ipsec")
        self.startOverlayManager(mode="ipsec")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_BondedTunnelTwoPrimaryHaIpsecJitter(self):
        self.systemVxoaPathCharTemp()