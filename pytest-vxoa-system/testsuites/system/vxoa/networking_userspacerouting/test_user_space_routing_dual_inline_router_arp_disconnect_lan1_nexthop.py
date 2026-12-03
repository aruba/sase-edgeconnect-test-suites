import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_inline_router_arp_disconnect_lan1_nexthop
]
class TestUserSpaceRoutingDualInlineRouterArpDisconnectLan1Nexthop(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31219: USR-TC-2005: Verify Arp table - Dual Inline Router - LAN0 to WAN0 - Pass-through, LAN1 to WAN1- Pass-through, Disconnect LAN1
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.nexthop = self.tb_params['VR18-G1']
        self.vrs_name = ['VR18']

    def test_UserSpaceRoutingDualInlineRouterArpDisconnectLan1Nexthop(self):
        self.systemVxoaUserSpaceRoutingArpDisconnectTemp()

    def addSubnets(self):
        self.step.genStep("Add lan side route.")
        self.spsessions[0].execute("subnet 0.0.0.0/0 nexthop %s dir from-wan" % self.nexthop)

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
