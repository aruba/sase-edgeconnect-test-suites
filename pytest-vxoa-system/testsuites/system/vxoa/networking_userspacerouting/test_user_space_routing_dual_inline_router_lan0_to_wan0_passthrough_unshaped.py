import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_inline_router_lan0_to_wan0_passthrough_unshaped
]
class TestUserSpaceRoutingDualInlineRouterLan0ToWan0PassthroughUnshaped(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-38745: USR-TC-2016: Dual Inline Router Mode - LAN0 to WAN0 Pass-through-Unshaped
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc1']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.cus_wan_routing = '%s (nexthop_%s_wan0)' % (self.pass_through_unshaped, self.wan_nh)
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh

    def test_UserSpaceRoutingDualInlineRouterLan0ToWan0PassthroughUnshaped(self):
        self.systemVxoaUserSpaceRoutingPassthroughUnshapedTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.wan_nh)) #WAN side route

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with %s." % self.pass_through_unshaped)
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority)


