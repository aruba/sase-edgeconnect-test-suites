import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelCrossConnectHtGreLatency
]
class TestBondedTunnelCrossConnectHtGreLatency(SystemVxoaPathCharTemp, TestCase):
    """
    VX0A-45899: Create a bonded tunnel with cross connect enabled in HT mode with gre and intrduce latency in one link,verify pathchar-state for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "cross_ht_latency"
        self.delay_jitter_loss = "50 0 0"
        self.ratio_low = 4
        self.ratio_high = 20
        self.multiCrossConnect = {"Group1": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                             self.wan_labels[self.drive_data['wan_labels'][1]]]}
        self.overlayType = "Cross"

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to gre")
        self.startOverlayManager(mode="gre")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_BondedTunnelCrossConnectHtGreLatency(self):
        self.systemVxoaPathCharTemp()