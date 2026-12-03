import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_inline_router_wan1_to_lan1_passthrough
]
class TestUserSpaceRoutingDualInlineRouterWan1ToLan1Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31820: USR-TC-2067: Dual Inline Router Mode - WAN1 to LAN1 Pass-through
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc2', 'tgc5']
        self.wan_nh = self.tb_params['VR15-G2']
        self.lan_nh = self.tb_params['VR18-G1']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip']]
        self.def_tunnel = 'nexthop_%s_wan1' % self.wan_nh
        self.cus_tunnel = 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0])
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh

    def test_UserSpaceRoutingDualInlineRouterWan1ToLan1Passthrough(self):
        self.systemVxoaUserSpaceRoutingPassthroughTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.wan_nh)) #WAN side route
