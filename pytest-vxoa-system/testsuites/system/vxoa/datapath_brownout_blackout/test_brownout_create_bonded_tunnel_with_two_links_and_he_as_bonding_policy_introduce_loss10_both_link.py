import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout
]
class TestBrownoutCreateBondedTunnelWithTwoLinkAndHEAsBondingPolicyLoss10BothLink(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45827:Configure overlay with MPLS as primary and INTERNET as backup; set brownout loss threshold to 3% using HE as bonding policy. Introduce 30% loss to both underlay tunnels
    author: Roxanne

     Tunnel black list     0x0
     Tunnel brown list     0x3
       Brown reason loss    0x3
       Brown reason latency 0x0
       Brown reason jitter  0x0
     Tunnel green list     0x0
     Tunnel current list   0x2
     Tunnel curr ids list  ( 138 )
     Bonded tunnel state brown 1
     Bonded tunnel state brown Latency 0
     Bonded tunnel state brown Loss 1
     Bonded tunnel state brown Jitter 0
    """

    def init(self):
        self.bonding_policy = 4
        self.overlay_name = "two_links"
        self.isBrownout = True
        self.delay_jitter_loss = "0 0 30"
        self.delay_jitter_loss_2 = "0 0 30"
        self.brownoutConfig = {'loss': 3, 'latency': 0, 'jitter': 0}
        #self.tunnel_black_brown_green_current_list = [['0x0', '0x3', '0x0', '0x2'], ['0x0', '0x3', '0x0', '0x1']]
        self.tunnel_black_brown_green_current_list = [['0x0', '0x3', '0x0', '0x3'], ['0x0', '0x3', '0x0', '0x3']]
        self.bonded_state_brown_latency_loss_jitter = ['1', '0', '1', '0']

    def test_brownout_create_bonded_tunnel_with_two_links_and_he_as_bonding_policy_introduce_loss10_both_link(self):
        self.systemVxoaBrownoutBlackoutTemp()
