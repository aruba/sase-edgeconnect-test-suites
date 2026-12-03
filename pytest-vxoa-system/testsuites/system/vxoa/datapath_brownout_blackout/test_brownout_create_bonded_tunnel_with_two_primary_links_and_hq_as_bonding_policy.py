import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout,
    pytest.mark.datapath_brownout_blackout_mini,
    pytest.mark.test_brownout_create_bonded_tunnel_with_two_primary_links_and_hq_as_bonding_policy
]
class TestBrownoutCreateBondedTunnelWithTwoPrimaryLinkAndHQAsBondingPolicy(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45780:Configure overlay with two primary links using HQ bonding policy. Send the traffic through the tunnel.
    author: Roxanne

    Tunnel black list     0x0
    Tunnel brown list     0x0
    Tunnel green list     0x3
    Tunnel current list   0x3
    Tunnel curr ids list  ( 302 303 )
    Bonded tunnel state brown 0
    Bonded tunnel state brown Latency 0
    Bonded tunnel state brown Loss 0
    Bonded tunnel state brown Jitter 0
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "two_pri_links"
        self.isBrownout = True
        self.tunnel_black_brown_green_current_list = [['0x0', '0x0', '0x3', '0x3']]
        self.bonded_state_brown_latency_loss_jitter = ['0', '0', '0', '0']

    def configureDelayJitterLossOnWanem(self):
        pass

    def verifyDelayJitterLossIntroduced(self, isAllZero=False):
        pass

    def after(self):
        pass

    def test_brownout_create_bonded_tunnel_with_two_primary_links_and_hq_as_bonding_policy(self):
        self.systemVxoaBrownoutBlackoutTemp()
