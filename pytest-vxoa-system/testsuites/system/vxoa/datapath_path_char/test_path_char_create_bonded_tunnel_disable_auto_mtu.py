import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_disable_auto_mtu
]
class TestBondedTunnelDisableAutoDiscoverMTU(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45921: Disable auto discover MTU and verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "auto_mtu"
        self.delay_jitter_loss = "100 100 5"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings disable auto Max BW")
        self.startOverlayManager(autoMtu=False, mtu=1600)
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_disable_auto_mtu(self):
        self.systemVxoaPathCharTemp()