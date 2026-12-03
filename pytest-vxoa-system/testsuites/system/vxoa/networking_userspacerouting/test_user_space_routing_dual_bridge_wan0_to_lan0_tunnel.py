import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_wan0_to_lan0_tunnel
]
class TestUserSpaceRoutingDualBridgeWan0ToLan0Tunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31725: USR-TC-147: Dual Brige Mode - WAN0 to LAN0 - Tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxd1']
        self.tgs_name = ['tgd1', 'tgb4']
        self.wan_nh = self.tb_params['VR8-G2']
        self.lan_nh = self.tb_params['VR11-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip'], self.tb_params['vxd1-mgmt0-ip']]
        self.def_lan_routing = 'nexthop_%s_bvi0' % self.lan_nh

    def test_user_space_routing_dual_bridge_wan0_to_lan0_tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-wan" % (self.tgs[1]['datapath_ip'], self.lan_nh)) #LAN side route

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))
