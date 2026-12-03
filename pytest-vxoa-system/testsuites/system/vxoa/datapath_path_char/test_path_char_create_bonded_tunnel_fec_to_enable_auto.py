import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_fec_enable_auto
]
class TestBondedTunnelFecToEnableAuto(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45925: Change FEC to enable / auto and verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "pc_fec"
        self.delay_jitter_loss = "100 100 5"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings FEC to enable")
        self.startOverlayManager(selectedFec="enable")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep("Config Overlay Manager Settings FEC to auto")
        self.startOverlayManager(selectedFec="auto")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_fec_to_enable_auto(self):
        self.systemVxoaPathCharTemp()