import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_inline_router_wan1_to_lan1_tunnel_sub_interface_with_tunnel
]
class TestUserSpaceRoutingDualInlineRouterWan1ToLan1TunnelSubInterfaceWithTunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-39282: USR-TC-2091: Dual Inline Router Mode - WAN1 to LAN1 Tunnel - Sub Interface with tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga1', 'tgc4']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.wan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxc1-wan0-ip'])[0]
        self.lan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxc1-lan0-ip'])[0]
        self.wan_ips = [self.wan_sub, self.tb_params['vxa1-wan0-ip']]
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh

    def test_user_space_routing_dual_inline_router_wan1_to_lan1_tunnel_sub_interface_with_tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Create sub interface to lan0 and wan0")
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0' % self.lan_sub)
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan 0' % (self.wan_sub, self.wan_nh))

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-wan" % (self.tgs[1]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-lan" % (self.tgs[0]['datapath_ip'], self.wan_nh)) #WAN side route

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr1' in x or 'rtr3' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))
