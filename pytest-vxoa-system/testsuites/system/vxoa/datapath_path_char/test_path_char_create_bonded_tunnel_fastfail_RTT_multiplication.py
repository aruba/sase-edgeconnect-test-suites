import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_create_bonded_tunnel_fastfail_RTT_multiplication
]
class TestBondedTunnelFastfailRTT(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45929: Change Fastfail RTT Multiplication Factor to zero and verify fastfail stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "fastfail_wt"
        self.delay_jitter_loss = "0 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings thresholds")
        self.startOverlayManager(fastfailWaitRtt=0)
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.sendIperfTraffic()
        self.step.genStep('Verify fastfail on appliance fastfail state is OK')
        self.verifyPathchar(self.spsessions[0], veriType='fastfail')

    def test_path_char_create_bonded_tunnel_fastfail_RTT_multiplication(self):
        self.systemVxoaPathCharTemp()