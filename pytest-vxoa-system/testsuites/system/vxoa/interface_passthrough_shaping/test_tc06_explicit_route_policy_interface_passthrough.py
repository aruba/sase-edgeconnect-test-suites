import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc06_explicit_route_policy_interface_passthrough
]
class TestExplicitRoutePolicyInterfacePassthrough(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52171: Explicit route policy :Validate passthrough traffic shaping over Interface passthrough tunnels.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc06_explicit_route_policy_interface_passthrough(self):
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True, add_route_policy=True, passthrough_tunnel="Passthrough_MPLS1_wan0")
        time.sleep(120) # waiting for previous flows to be cleared
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_int_shaper=True, send_passthrough_traffic=True, add_route_policy=True, passthrough_tunnel="Passthrough_MPLS1_wan0")
        self.addpolicyroute(default=True)
