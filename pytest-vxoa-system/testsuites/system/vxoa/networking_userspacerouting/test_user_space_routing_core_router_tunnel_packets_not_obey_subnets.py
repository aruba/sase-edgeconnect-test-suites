import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_router_tunnel_packets_not_obey_subnets
]
class TestUserSpaceRoutingCoreRouterTunnelPacketsNotObeySubnets(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43384: Router; verify tunnel packets do not obey routing/subnets rule; they should go out using their respected WAN NH.
    author: yizhang
    """
    """
    VXOA-43655: On Router mode appliance, flows uses routing/subnets rule rather than the tunnel
    Manoj Dutta: This bug has been resolved as a duplicate of VXOA-39860 OPEN.
    """

    def init(self):
        self.sps_name = ['a1', 'b1']
        self.tgs_name = ['tga1', 'tgb4']
        self.wan_ips = [self.tb_params['vxa1-wan0-ip'], self.tb_params['vxb1-bvi0-ip']]
        self.metric = 30
        self.def_lan_routing = 'nexthop_%s_wan0' % self.tb_params['VR1-G2']

    def test_user_space_routing_core_router_tunnel_packets_not_obey_subnets(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr protocol:icmp" % (self.priority))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def addSubnets(self):
        self.step.genStep("Add subnet %s nexthop %s." % (self.tgs[1]['datapath_ip'], self.tb_params['VR2-G2']))
        self.spsessions[0].execute("subnet %s/32 nexthop %s metric %s" % (self.tgs[1]['datapath_ip'], self.tb_params['VR2-G2'], self.metric))

        self.step.genStep("Add subnet %s nexthop %s." % (self.tgs[1]['datapath_ip'], self.tb_params['VR11-G1']))
        self.spsessions[1].execute("subnet %s/32 nexthop %s metric %s" % (self.tgs[1]['datapath_ip'], self.tb_params['VR11-G1'], self.metric))

    def changeDeployment(self):
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("system router rtr2 create interface wan0 lan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0"
                                   % (self.tb_params['vxa1-wan0-ip'], self.tb_params['VR1-G2']))

    def restoreDeployment(self):
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("system router rtr2 create interface wan0 both")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0"
                                   %(self.tb_params['vxa1-wan0-ip'],self.tb_params['VR1-G2']))
