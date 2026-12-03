import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.dev_test_datapath_pathchar,
    pytest.mark.datapath_path_char_mini,
    pytest.mark.TestBondedTunnelCrossConnectHeUdpLatency
]
class TestBondedTunnelCrossConnectHeUdpLatency(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45900: Create a bonded tunnel with cross connect enabled in HE mode with udp and introduce latency in one link, verify pathchar stats for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 4
        self.overlay_name = "cross_he_latency"
        self.delay_jitter_loss = "50 0 0"
        self.ratio_low = 4
        self.ratio_high = 20
        self.multiCrossConnect = {"Group1": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                             self.wan_labels[self.drive_data['wan_labels'][1]]]}
        self.overlayType = "Cross"

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to udp")
        self.startOverlayManager(mode="udp")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_BondedTunnelCrossConnectHeUdpLatency(self):
        self.systemVxoaPathCharTemp()