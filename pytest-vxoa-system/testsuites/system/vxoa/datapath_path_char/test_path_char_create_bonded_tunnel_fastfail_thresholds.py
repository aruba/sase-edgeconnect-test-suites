import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_create_bonded_tunnel_fastfail_thresholds
]
class TestBondedTunnelFastfailthresholds(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45927: Change fastfail thresholds for latency loss and jitter, verify fastfail stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "tunnel_lls"
        self.delay_jitter_loss = "70 50 10"
        self.ratio_low = 4
        self.ratio_high = 20
        #tunnel setting
        self.jitterExp = 50
        self.latencyExp = 70
        self.lossExp = 1000

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings thresholds")
        self.startOverlayManager(jitter=self.jitterExp, latency=self.latencyExp, lossVal=self.lossExp)
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.sendIperfTraffic()
        time.sleep(10)
        self.step.genStep("Verify fastfail on appliance fastfail will changed, but won't work")
        self.verifyPathchar(self.spsessions[0], veriType='fastfail')

    def test_path_char_create_bonded_tunnel_fastfail_thresholds(self):
        self.systemVxoaPathCharTemp()