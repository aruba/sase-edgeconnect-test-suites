import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_cross_connect_hq_ipsecudp_jitter
]
class TestBondedTunnelCrossConnecHQIpsecUDPJitter(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45910: Create a bonded tunnel with cross connect enabled in HQ mode with ipsec-udp and introduce jitter in one link,
    verify pathchar-state for underlay and overlay tunnels
    author:zdai
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "cross_hq_jitter"
        self.delay_jitter_loss = "0 50 0"
        self.ratio_low = 4
        self.ratio_high = 20
        self.multiCrossConnect = {"Group1": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                             self.wan_labels[self.drive_data['wan_labels'][1]]]}
        self.overlayType = "Cross"

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec-udp")
        self.startOverlayManager(mode="ipsec_udp")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_with_cross_connect_and_hq_ipsecudp_introduce_jitter(self):
        self.systemVxoaPathCharTemp()