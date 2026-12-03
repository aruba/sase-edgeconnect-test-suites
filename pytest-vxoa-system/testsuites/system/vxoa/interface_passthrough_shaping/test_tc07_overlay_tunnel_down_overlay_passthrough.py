import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc07_overlay_tunnel_down_overlay_passthrough
]
class TestOverlayTunnelDownOverlayPassthrough(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52172: Validate passthrough traffic shaping over Overlay passthrough tunnels by overlay down.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc07_overlay_tunnel_down_overlay_passthrough(self):
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True, verify_qos_shaping=False, send_tunnel_traffic=True)
        time.sleep(60) # waiting for previous flows to be cleared
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_int_shaper=True, verify_qos_shaping=False, send_tunnel_traffic=True)
        self.changetunnelstate(tunnel="MPLS1-MPLS1", state="down")
        self.changetunnelstate(tunnel="INET1-INET1", state="down")
        self.tunnelUpCount = 5
        self.systemVxoaIntPassShape(apply_overlay=False, enable_wan_shaper=True, disable_int_shaper=True, verify_qos_shaping=True, send_tunnel_traffic=True)
        time.sleep(120) # waiting for previous flows to be cleared
        self.systemVxoaIntPassShape(apply_overlay=False, enable_int_shaper=True, verify_qos_shaping=True, send_tunnel_traffic=True)
        self.changetunnelstate(tunnel="MPLS1-MPLS1", state="up")
        self.changetunnelstate(tunnel="INET1-INET1", state="up")
        self.tunnelUpCount = 8
