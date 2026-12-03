import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_fec_ratio
]
class TestBondedTunnelFecRatio(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45926: Change FEC ratio for different bonded policies and verify pathchar stats
    author:zdai
    """

    def init(self):
        policyList = [1, 2, 3, 4]
        self.bonding_policy = int(random.choice(policyList))
        self.overlay_name = "fec_ratio"
        self.delay_jitter_loss = "0 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        list = [1, 2, 5, 10, 20]
        slice = int(random.choice(list))
        self.step.genStep("Config Overlay Manager Settings FEC Ratio 1:%s" % slice)
        self.startOverlayManager(selectedFec="enable", fecRatio=slice)
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_fec_ratio(self):
        self.systemVxoaPathCharTemp()