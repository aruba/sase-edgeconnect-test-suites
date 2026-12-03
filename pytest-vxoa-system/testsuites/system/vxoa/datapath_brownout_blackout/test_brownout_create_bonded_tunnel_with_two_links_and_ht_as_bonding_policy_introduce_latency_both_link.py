import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout
]
class TestBrownoutCreateBondedTunnelWithTwoLinkAndHTAsBondingPolicyLatencyBothLink(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45814:Configure overlay with MPLS as primary and INTERNET as backup; set brownout latency threshold to 50ms using HT as bonding policy. Introduce 70ms latency to both underlay tunnels.
    author: Roxanne

    Tunnel black list     0x0
    Tunnel brown list     0x3
      Brown reason loss    0x0
      Brown reason latency 0x3
      Brown reason jitter  0x0
    Tunnel green list     0x0
    Tunnel current list   0x1
    Tunnel curr ids list  ( 92 )
    Bonded tunnel state brown 1
    Bonded tunnel state brown Latency 1
    Bonded tunnel state brown Loss 0
    Bonded tunnel state brown Jitter 0
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "two_links"
        self.isBrownout = True
        self.delay_jitter_loss = "70 0 0"
        self.delay_jitter_loss_2 = "70 0 0"
        self.brownoutConfig = {'loss': 0, 'latency': 50, 'jitter': 0}
        self.tunnel_black_brown_green_current_list = [['0x0', '0x3', '0x0', '0x3'], ['0x0', '0x3', '0x0', '0x3']]
        self.bonded_state_brown_latency_loss_jitter = ['1', '1', '0', '0']

    def test_brownout_create_bonded_tunnel_with_two_links_and_ht_as_bonding_policy_introduce_latency_both_link(self):
        self.systemVxoaBrownoutBlackoutTemp()
