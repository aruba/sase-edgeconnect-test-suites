import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_inline_router_arp_disconnect_lan0_nexthop
]
class TestUserSpaceRoutingDualInlineRouterArpDisconnectLan0Nexthop(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31218: USR-TC-2004: Verify Arp table - Dual Inline Router - LAN0 to WAN0 - Pass-through, LAN1 to WAN1- Pass-through, Disconnect LAN0
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.nexthop = self.tb_params['VR17-G1']
        self.vrs_name = ['VR17']

    def test_UserSpaceRoutingDualInlineRouterArpDisconnectLan0Nexthop(self):
        self.systemVxoaUserSpaceRoutingArpDisconnectTemp()

    def addSubnets(self):
        self.step.genStep("Add lan side route.")
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s dir from-wan" % self.nexthop)

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
