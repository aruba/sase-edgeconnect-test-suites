import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout,
    pytest.mark.datapath_brownout_blackout_mini,
    pytest.mark.test_brownout_create_bonded_tunnel_with_two_primary_links_and_he_as_bonding_policy
]
class TestBrownoutCreateBondedTunnelWithTwoPrimaryLinkAndHEAsBondingPolicy(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-45818:Configure overlay with two primary links using HE bonding policy. Send the traffic through the tunnel.
    You should see data getting load balanced between two links. Verify the details in command "show int tunnel <BT> "
    author: Roxanne

    Tunnel black list     0x0
    Tunnel brown list     0x0
    Tunnel green list     0x3
    Tunnel current list   0x3
    Tunnel curr ids list  ( 262 263 )
    Bonded tunnel state brown 0
    Bonded tunnel state brown Latency 0
    Bonded tunnel state brown Loss 0
    Bonded tunnel state brown Jitter 0

    """

    def init(self):
        self.bonding_policy = 4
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

    def test_brownout_create_bonded_tunnel_with_two_primary_links_and_he_as_bonding_policy(self):
        self.systemVxoaBrownoutBlackoutTemp()
