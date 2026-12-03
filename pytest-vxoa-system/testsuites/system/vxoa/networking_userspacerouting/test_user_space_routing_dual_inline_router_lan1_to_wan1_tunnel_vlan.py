import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_inline_router_lan1_to_wan1_tunnel_vlan
]
class TestUserSpaceRoutingDualInlineRouterLan1ToWan1TunnelVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31808: USR-TC-2035: Dual Inline Router Mode - LAN1 to WAN1 Tunnel - VLAN
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tgc5', 'tga1']
        self.wan_nh = self.tb_params['VR15-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR18-G1-VLAN-IP']
        self.wan_ips = [self.tb_params['vxc1-wan1-vlan-ip'], self.tb_params['vxa1-wan0-ip']]
        self.def_lan_routing = 'nexthop_%s_lan1.%s' % (self.lan_nh, self.tb_params['vxc1-lan1-vlan-id'])

    def test_UserSpaceRoutingDualInlineRouterLan1ToWan1TunnelVlan(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def before(self):
        self.step.genStep('Configure tg source ip with the vlan ip.')
        self.tgs[0]['datapath_ip'] = self.tb_params['tgc5-eth1-vlan-ip']
        self.confTgDefRoute(self.tb_params['VR18-G3-VLAN-IP'])

    def changeDeployment(self):
        self.step.genStep("Add VLAN interfaces lan1.x and wan1.x.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        self.spsessions[0].execute('system router rtr2 create interface lan1 lan')
        self.spsessions[0].execute('system router rtr4 create interface wan1 wan')
        self.spsessions[0].execute('system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan %s' % (self.tb_params['vxc1-lan1-vlan-ip'], self.tb_params['vxc1-lan1-vlan-id']))
        self.spsessions[0].execute('system router rtr4 ip %s /24 nexthop %s vlan %s' % (self.tb_params['vxc1-wan1-vlan-ip'], self.wan_nh, self.tb_params['vxc1-wan1-vlan-id']))

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-wan" % (self.tgs[0]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-lan" % (self.tgs[1]['datapath_ip'], self.wan_nh)) #WAN side route

    def restore(self):
        self.step.genStep("Restore tg default route.")
        self.confTgDefRoute(self.tb_params['VR18-G3'])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr2", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
