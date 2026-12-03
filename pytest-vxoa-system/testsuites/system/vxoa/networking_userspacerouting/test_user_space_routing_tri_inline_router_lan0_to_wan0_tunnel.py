import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_tri_inline_router_lan0_to_wan0_tunnel
]
class TestUserSpaceRoutingTriInlineRouterLan0ToWan0Tunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31824: USR-TC-2156: Tri Inline Router Mode - LAN0 to WAN0 - Tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tgc4', 'tga1']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxa1-wan0-ip']]
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh

    def test_UserSpaceRoutingTriInlineRouterLan0ToWan0Tunnel(self):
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
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-wan" % (self.tgs[0]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-lan" % (self.tgs[1]['datapath_ip'], self.wan_nh)) #WAN side route

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr5", "no system router rtr6"]
        for cmd in cmds: self.spsessions[0].execute(cmd)
