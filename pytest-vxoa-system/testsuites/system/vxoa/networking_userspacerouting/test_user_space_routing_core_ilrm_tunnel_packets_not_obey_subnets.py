import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_tunnel_packets_not_obey_subnets
]
class TestUserSpaceRoutingCoreIlrmTunnelPacketsNotObeySubnets(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43382: ILRM; verify tunnel packets do not obey routing/subnets rule; they should go out using their respected WAN NH.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1', 'b1']
        self.tgs_name = ['tgc4', 'tgb4']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip'], self.tb_params['vxb1-bvi1-ip']]
        self.metric = 30
        self.def_lan_routing = 'nexthop_%s_lan0' % self.tb_params['VR17-G1']

    def test_user_space_routing_core_ilrm_tunnel_packets_not_obey_subnets(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr protocol:icmp" % (self.priority))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def addSubnets(self):
        self.step.genStep("Add subnet %s nexthop %s." % (self.tgs[1]['datapath_ip'], self.tb_params['VR14-G2']))
        self.spsessions[0].execute("subnet %s/32 nexthop %s metric %s" % (self.tgs[1]['datapath_ip'], self.tb_params['VR14-G2'], self.metric))
        self.verifySubnetUP(self.tgs[1]['datapath_ip'], self.tb_params['VR14-G2'])

        self.spsessions[0].execute("subnet %s/32 nexthop %s metric %s" % (self.tgs[0]['datapath_ip'], self.tb_params['VR17-G1'], self.metric))
        self.verifySubnetUP(self.tgs[0]['datapath_ip'], self.tb_params['VR17-G1'])
        self.spsessions[1].execute("subnet %s/32 nexthop %s metric %s" % (self.tgs[1]['datapath_ip'], self.tb_params['VR11-G1'], self.metric))



