import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout,
    pytest.mark.test_brownout_create_bonded_tunnel_with_two_primary_links_and_hq_as_bonding_policy_introduce_loss05
]
class TestBrownoutCreateBondedTunnelWithTwoPrimaryLinkAndHQAsBondingPolicyLoss05(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45781:Configure overlay with two primary links using HQ bonding policy and add brownout threshold of 0.5% loss. Introduce loss of 1.5% on one link.
    author: Roxanne

    Tunnel black list     0x0
    Tunnel brown list     0x1
      Brown reason loss    0x1
      Brown reason latency 0x0
      Brown reason jitter  0x0
    Tunnel green list     0x2
    Tunnel current list   0x3
    Tunnel curr ids list  ( 327 328 )
    Bonded tunnel state brown 0
    Bonded tunnel state brown Latency 0
    Bonded tunnel state brown Loss 0
    Bonded tunnel state brown Jitter 0
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "two_pri_links"
        self.isBrownout = True
        self.delay_jitter_loss = "0 0 1"
        self.brownoutConfig = {'loss': 0.5, 'latency': 0, 'jitter': 0}
        self.tunnel_black_brown_green_current_list = [['0x0', '0x2', '0x1', '0x3'], ['0x0', '0x1', '0x2', '0x3']]
        self.bonded_state_brown_latency_loss_jitter = ['0', '0', '0', '0']

    def test_brownout_create_bonded_tunnel_with_two_primary_links_and_hq_as_bonding_policy_introduce_loss05(self):
        self.systemVxoaBrownoutBlackoutTemp()
