import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_wan1_to_lan1_tunnel_vlan_and_native_vlan_with_tunnel
]
class TestIPV6DualInlineRouterWan1toLan1TunnelVlanAndNativeVlanWithTunnel(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39222: Dual Inline Router Mode - WAN1 to LAN1 - Tunnel- VLAN and Native VLAN with tunnel- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga3', 'tgc5']
        self.vrs_name = ['VR15', 'VR18']
        self.wan_nh = self.tb_params['VR15-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR18-G1-VLAN-IP']
        self.wan_ips = [self.tb_params['vxc1-wan1-vlan-ip'], self.tb_params['vxa1-wan1-ip']]
        self.def_lan_routing = 'nexthop_%s_lan1.%s' % (self.lan_nh, self.tb_params['vxc1-lan1-vlan-id'])
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tga3-eth1'])[0]

    def test_ipv6_dual_inline_router_mode_wan1_to_lan1_tunnel_vlan_and_native_vlan_with_tunnel(self):
        self.systemVxoaIPv6TunnelTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute(
                "subnet %s/64 nexthop %s dir from-wan" % (self.lan_sub, self.lan_nh))  # LAN side route
        self.spsessions[0].execute(
                "subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh))  # WAN side route

    def changeDeployment(self):
        self.step.genStep("Add VLAN interfaces lan1.x and wan1.x.(Existing interfaces are Native VLAN interfaces.)")
        self.spsessions[0].execute('system router rtr2 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-lan1-vlan-ip'], self.lan_nh,
                                    self.tb_params['vxc1-lan1-vlan-id']))
        self.spsessions[0].execute('system router rtr4 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-wan1-vlan-ip'], self.wan_nh,
                                    self.tb_params['vxc1-wan1-vlan-id']))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr2", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)