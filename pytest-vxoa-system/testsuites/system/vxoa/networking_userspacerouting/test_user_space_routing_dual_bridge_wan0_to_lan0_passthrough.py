import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_wan0_to_lan0_passthrough
]
class TestUserSpaceRoutingDualBridgeWan0ToLan0Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31722: USR-TC-133: Dual Brige Mode - WAN0 to LAN0 Pass-through
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb1', 'tgb4']
        self.wan_nh = self.tb_params['VR8-G2']
        self.lan_nh = self.tb_params['VR11-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip']]
        self.def_tunnel = 'nexthop_%s_bvi0' % self.wan_nh
        self.cus_tunnel = 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0])

    def before(self):
        self.def_wan_routing = '%s (%s%s)' % (self.pass_through, self.bridge, ' wan0' if self.beyond820 else '')
        self.def_lan_routing = self.bridge + '%s' % (' lan0' if self.beyond820 else '')
        self.cus_wan_routing = '%s (%s%s)' % (self.cus_tunnel, self.bridge if self.beyond819 else self.def_tunnel, ' wan0' if self.beyond820 else '')

    def test_user_space_routing_dual_bridge_wan0_to_lan0_passthrough(self):
        self.systemVxoaUserSpaceRoutingPassthroughTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def addSubnets(self):
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.wan_nh))
