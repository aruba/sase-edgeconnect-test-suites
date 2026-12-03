import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_create_bonded_tunnel_coalescing_wait
]
class TestBondedTunnelCoalescingWait(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45923: Change coalescing wait time and verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "coale_wait"
        self.delay_jitter_loss = "0 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings disable coalescing")
        self.startOverlayManager(coalesceWait=50)
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_coalescing_wait(self):
        self.systemVxoaPathCharTemp()