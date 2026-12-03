import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_inline_router_wan0_to_lan0_tunnel_vlan_sub_interface_native_vlan
]
class TestUserSpaceRoutingDualInlineRouterWan0ToLan0TunnelVlanSubInterfaceNativeVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-38816: USR-TC-2092: Dual Inline Router Mode - WAN0 to LAN0 Tunnel - VLAN, Sub Interface and Native VLAN
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga1', 'tgc4']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.wan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxc1-wan0-ip'])[0]
        self.lan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxc1-lan0-ip'])[0]
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxa1-wan0-ip']]
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh

    def test_user_space_routing_dual_inline_router_wan0_to_lan0_tunnel_vlan_sub_interface_native_vlan(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Create sub interfaces, vlans to lan0 and wan0")
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0' % self.lan_sub)
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan 0' % (self.wan_sub, self.wan_nh))
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s' % (self.tb_params['vxc1-lan0-vlan-ip'], self.tb_params['vxc1-lan0-vlan-id']))
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan %s' % (self.tb_params['vxc1-wan0-vlan-ip'], self.tb_params['VR14-G2-VLAN-IP'], self.tb_params['vxc1-wan0-vlan-id']))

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
        cmds = ["no system router rtr1", "no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr1' in x or 'rtr3' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
