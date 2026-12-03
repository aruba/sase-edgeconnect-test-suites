import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_tri_inline_router_wan1_to_lan1_tunnel
]
class TestUserSpaceRoutingTriInlineRouterWan1ToLan1Tunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31887: USR-TC-2232: Tri Inline Router Mode - WAN1 to LAN1 - Tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga3', 'tgc5']
        self.wan_nh = self.tb_params['VR15-G2']
        self.lan_nh = self.tb_params['VR18-G1']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip'], self.tb_params['vxa1-wan1-ip']]
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh

    def test_UserSpaceRoutingTriInlineRouterWan1ToLan1Tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Create interfaces lan2 and wan2.")
        self.spsessions[0].execute('system router rtr5 create interface lan2 lan')
        self.spsessions[0].execute('system router rtr6 create interface wan2 wan')
        self.spsessions[0].execute('system router rtr5 ip %s /24 nexthop 0.0.0.0 vlan 0' % self.tb_params['vxc1-lan2-ip'])
        self.spsessions[0].execute('system router rtr6 ip %s /24 nexthop %s vlan 0' % (self.tb_params['vxc1-wan2-ip'], self.tb_params['VR16-G2']))
        output = self.spsessions[0].execute('show system')
        assert_true('lan2' in output)
        assert_true('wan2' in output)

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-wan" % (self.tgs[1]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-lan" % (self.tgs[0]['datapath_ip'], self.wan_nh)) #WAN side route

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr5", "no system router rtr6"]
        for cmd in cmds: self.spsessions[0].execute(cmd)
