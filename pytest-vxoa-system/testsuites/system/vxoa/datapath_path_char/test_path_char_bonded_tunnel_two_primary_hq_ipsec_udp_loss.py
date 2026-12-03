import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelTwoPrimaryHqIpsecUdpLoss
]
class TestBondedTunnelTwoPrimaryHqIpsecUdpLoss(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45874: Create a bonded tunnel with two primary links in HQ mode with ipsec-udp and introduce loss in one link,verify pathchar-state for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "primay_hq_loss"
        self.delay_jitter_loss = "0 0 50"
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

    def test_BondedTunnelTwoPrimaryHqIpsecUdpLoss(self):
        self.systemVxoaPathCharTemp()
        
