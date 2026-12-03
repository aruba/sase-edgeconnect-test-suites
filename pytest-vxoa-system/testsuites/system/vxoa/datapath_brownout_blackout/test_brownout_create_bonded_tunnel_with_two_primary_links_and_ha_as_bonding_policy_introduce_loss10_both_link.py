import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout
]
class TestBrownoutCreateBondedTunnelWithTwoPrimaryLinkAndHAAsBondingPolicyLoss10BothLink(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45765:Configure overlay with two primary links using HA bonding policy and add brownout threshold of 3% loss. Introduce loss 30% to both underlay tunnels so that both tunnels goes into brownout; Data on best link and parity packets second best link.
    author: Roxanne

    Tunnel black list     0x0
    Tunnel brown list     0x3
       Brown reason loss    0x3
       Brown reason latency 0x0
       Brown reason jitter  0x0
    Tunnel green list     0x0
    Tunnel current list   0x3
    Tunnel curr ids list  ( 268 269 )
    Bonded tunnel state brown 0
    Bonded tunnel state brown Latency 0
    Bonded tunnel state brown Loss 0
    Bonded tunnel state brown Jitter 0
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "two_pri_links"
        self.isBrownout = True
        self.delay_jitter_loss = "0 0 20"
        self.delay_jitter_loss_2 = "0 0 20"
        self.brownoutConfig = {'loss': 3, 'latency': 0, 'jitter': 0}
        self.tunnel_black_brown_green_current_list = [['0x0', '0x3', '0x0', '0x3']]
        self.bonded_state_brown_latency_loss_jitter = ['0', '0', '0', '0']

    def test_brownout_create_bonded_tunnel_with_two_primary_links_and_ha_as_bonding_policy_introduce_loss10_both_link(self):
        self.systemVxoaBrownoutBlackoutTemp()
