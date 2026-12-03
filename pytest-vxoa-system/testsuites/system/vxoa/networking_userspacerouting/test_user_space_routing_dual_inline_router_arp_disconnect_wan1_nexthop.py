import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_inline_router_arp_disconnect_wan1_nexthop
]
class TestUserSpaceRoutingDualInlineRouterArpDisconnectWan1Nexthop(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31217: USR-TC-2003: Verify Arp table - Dual Inline Router - LAN0 to WAN0 - Pass-through, LAN1 to WAN1- Pass-through, Disconnect WAN1
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.nexthop = self.tb_params['VR15-G2']
        self.vrs_name = ['VR15']

    def test_UserSpaceRoutingDualInlineRouterArpDisconnectWan1Nexthop(self):
        self.systemVxoaUserSpaceRoutingArpDisconnectTemp()

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
