import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_inline_router_lan0_to_lan1_passthrough_unshaped
]
class TestUserSpaceRoutingDualInlineRouterLan0ToLan1PassthroughUnshaped(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-46039: Dual Inline Router Mode - LAN0 to LAN1 - Pass-through Unshaped

    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc5']
        self.wan_nh = self.tb_params['VR18-G1']
        self.lan_nh = self.tb_params['VR17-G1']
        self.def_wan_routing = 'pass-through-unshaped (nexthop_%s_lan1)' % self.wan_nh
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh

    def test_UserSpaceRoutingDualInlineRouterLan0ToLan1PassthroughUnshaped(self):
        self.systemVxoaUserSpaceRoutingLanToLanPassthroughUnshapedTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.wan_nh)) #WAN side route
        time.sleep(3)