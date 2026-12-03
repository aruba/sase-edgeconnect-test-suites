import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout
]
class TestBrownoutCreateBondedTunnelWithTwoPrimaryLinkAndHTAsBondingPolicyJitterBothLink(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45807:Configure overlay with two primary links using HT bonding policy and add brownout threshold of 10ms jitter. Introduce 20ms latency and 50ms jitter to both underlay tunnels
    author: Roxanne

     Tunnel black list     0x0
     Tunnel brown list     0x3
       Brown reason loss    0x0
       Brown reason latency 0x0
       Brown reason jitter  0x3
     Tunnel green list     0x0
     Tunnel current list   0x3
     Tunnel curr ids list  ( 193 )
     Bonded tunnel state brown 1
     Bonded tunnel state brown Latency 0
     Bonded tunnel state brown Loss 0
     Bonded tunnel state brown Jitter 1
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "two_pri_links"
        self.isBrownout = True
        self.delay_jitter_loss = "20 100 0"
        self.delay_jitter_loss_2 = "20 100 0"
        self.brownoutConfig = {'loss': 0, 'latency': 0, 'jitter': 5}
        self.tunnel_black_brown_green_current_list = [['0x0', '0x3', '0x0', '0x3']]
        self.bonded_state_brown_latency_loss_jitter = ['1', '0', '0', '1']

    def verifyPathcharIntroducedStateForOverlayAndUnderlay(self):
        if self.beyond819:
            self.step.genStep('Verify %s Path char state' % self.tunnel_overlay)
            self.verifyPathcharState(self.tunnel_overlay, self.path_tx_state[0], self.path_rx_state[0])
            self.step.genStep('Verify %s Path char state' % self.tunnel_mpls)
            self.verifyPathcharState(self.tunnel_mpls, self.path_tx_state[0], self.path_rx_state[0])
            self.step.genStep('Verify %s Path char state' % self.tunnel_internet)
            self.verifyPathcharState(self.tunnel_internet, self.path_tx_state[0], self.path_rx_state[0])

    def test_brownout_create_bonded_tunnel_two_primary_links_and_ht_as_bonding_policy_introduce_jitter_both_link(self):
        self.systemVxoaBrownoutBlackoutTemp()
