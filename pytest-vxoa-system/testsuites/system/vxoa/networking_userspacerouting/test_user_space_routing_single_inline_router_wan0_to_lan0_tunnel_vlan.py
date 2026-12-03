import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_single_inline_router_wan0_to_lan0_tunnel_vlan
]
class TestUserSpaceRoutingSingleInlineRouterWan0ToLan0TunnelVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31823: USR-TC-1984: Single Inline Router Mode - WAN0 to LAN0 Tunnel - VLAN
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga2', 'tgc4']
        self.wan_nh = self.tb_params['VR14-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR17-G1-VLAN-IP']
        self.wan_ips = [self.tb_params['vxc1-wan0-vlan-ip'], self.tb_params['vxa1-lan0-ip']]
        self.def_lan_routing = 'nexthop_%s_lan0.%s' % (self.lan_nh, self.tb_params['vxc1-lan0-vlan-id'])

    def test_UserSpaceRoutingSingleInlineRouterWan0ToLan0TunnelVlan(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def before(self):
        self.step.genStep('Configure tg source ip with the vlan ip.')
        self.tgs[1]['datapath_ip'] = self.tb_params['tgc4-eth1-vlan-ip']
        self.confTgDefRoute(self.tb_params['VR17-G3-VLAN-IP'], 1)

    def changeDeployment(self):
        self.step.genStep("Change appliance to single inline router with VLANs.")
        self.spsessions[0].execute('no system router rtr1')
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        self.spsessions[0].execute('system router rtr1 create interface lan0 lan')
        self.spsessions[0].execute('system router rtr3 create interface wan0 wan')
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s' % (
        self.tb_params['vxc1-lan0-vlan-ip'], self.tb_params['vxc1-lan0-vlan-id']))
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan %s' % (
        self.tb_params['vxc1-wan0-vlan-ip'], self.wan_nh, self.tb_params['vxc1-wan0-vlan-id']))
        output = self.spsessions[0].execute('show system')
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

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
        cmds = ["no system router rtr1", "no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def restore(self):
        self.step.genStep("Restore tg default route.")
        self.confTgDefRoute(self.tb_params['VR17-G3'], 1)
