import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout,
    pytest.mark.test_brownout_create_bonded_tunnel_with_two_primary_links_and_ha_as_bonding_policy_introduce_loss50
]
class TestBrownoutCreateBondedTunnelWithTwoPrimaryLinkAndHAAsBondingPolicyLoss50(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45762:Configure overlay with two primary links using HA bonding policy and add brownout threshold of 3% loss. Introduce loss of 50% on one link.
    author: Roxanne

    Tunnel black list     0x0
    Tunnel brown list     0x2
      Brown reason loss    0x2
      Brown reason latency 0x0
      Brown reason jitter  0x0
    Tunnel green list     0x1
    Tunnel current list   0x1
    Tunnel curr ids list  ( 117 )
    Bonded tunnel state brown 0
    Bonded tunnel state brown Latency 0
    Bonded tunnel state brown Loss 0
    Bonded tunnel state brown Jitter 0
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "two_pri_links"
        self.isBrownout = True
        self.delay_jitter_loss = "0 0 50"
        self.brownoutConfig = {'loss': 3, 'latency': 0, 'jitter': 0}
        #if not self.beyond8195:
        #   self.tunnel_black_brown_green_current_list = [['0x0', '0x2', '0x1', '0x1'], ['0x0', '0x1', '0x2', '0x2']]
        #else:
            # new brownout behavior in <redacted-ip>
        self.tunnel_black_brown_green_current_list = [['0x0', '0x2', '0x1', '0x3'], ['0x0', '0x1', '0x2', '0x3']]
        self.bonded_state_brown_latency_loss_jitter = ['0', '0', '0', '0']

    def test_brownout_create_bonded_tunnel_with_two_primary_links_and_ha_as_bonding_policy_introduce_loss50(self):
        self.systemVxoaBrownoutBlackoutTemp()