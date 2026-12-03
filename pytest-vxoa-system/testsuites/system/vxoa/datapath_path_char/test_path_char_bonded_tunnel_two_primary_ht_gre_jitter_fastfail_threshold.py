import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBondedTunnelTwoPrimaryHtGreJitterFastfailThreshold
]
class TestBondedTunnelTwoPrimaryHtGreJitterFastfailThreshold(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45887: Create a bonded tunnel with two primary links in HT mode with gre, and introduce jitter in one link, verify fastfail threshold
    author: shchen
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "primay_ht_jft"
        self.delay_jitter_loss = "0 50 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to gre and settings thresholds")
        self.startOverlayManager(mode="gre")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.sendIperfTraffic()
        self.step.genStep("Verify fastfail on appliance fastfail will changed, but won't work")
        self.verifyPathchar(self.spsessions[0], veriType='fastfail')


    def test_BondedTunnelTwoPrimaryHtGreJitterFastfailThreshold(self):
        self.systemVxoaPathCharTemp()
        