import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc05_explicit_route_policy_overlay_passthrough
]
class TestExplicitRoutePolicyOverlayPassthrough(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52170: Explicit route policy :Validate passthrough traffic shaping over Overlay passthrough tunnels.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc05_explicit_route_policy_overlay_passthrough(self):
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True, add_route_policy=True, passthrough_tunnel="Passthrough_MPLS1_mplsfb")
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_int_shaper=True, send_passthrough_traffic=True, add_route_policy=True, passthrough_tunnel="Passthrough_MPLS1_mplsfb")
        self.addpolicyroute(default=True)
