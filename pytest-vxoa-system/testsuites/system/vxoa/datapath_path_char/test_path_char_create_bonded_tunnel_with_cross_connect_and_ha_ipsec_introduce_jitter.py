import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_cross_connect_ha_ipsec_jitter
]
class TestBondedTunnelCrossConnecHAIpsecJitter(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45909: Create a bonded tunnel with cross connect enabled in HA mode with ipsec and introduce jitter in one link,
    verify the pathchar stats for underlay and overlay tunnels
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "cross_ha_jitter"
        self.delay_jitter_loss = "0 50 0"
        self.ratio_low = 4
        self.ratio_high = 20
        self.multiCrossConnect = {"Group1": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                             self.wan_labels[self.drive_data['wan_labels'][1]]]}
        self.overlayType = "Cross"

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec")
        self.startOverlayManager(mode="ipsec")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_with_cross_connect_and_ha_ipsec_introduce_jitter(self):
        self.systemVxoaPathCharTemp()