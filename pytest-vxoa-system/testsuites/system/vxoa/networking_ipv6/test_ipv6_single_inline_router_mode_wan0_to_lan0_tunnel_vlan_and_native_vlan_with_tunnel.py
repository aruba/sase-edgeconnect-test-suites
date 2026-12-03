import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_single_inline_router_mode_wan0_to_lan0_tunnel_vlan_and_native_vlan_with_tunnel
]
class TestIPV6SingleInlineRouterWan0toLan0TunnelVlanAndNativeVlanWithTunnel(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39149: Single Inline Router Mode - WAN0 to LAN0 - Tunnel- VLAN and Native VLAN with tunnel- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga1', 'tgc4']
        self.vrs_name = ['VR14', 'VR17']
        self.wan_nh = self.tb_params['VR14-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR17-G1-VLAN-IP']
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxa1-wan0-ip']]
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc4-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tga1-eth1'])[0]
        self.def_lan_routing = 'nexthop_%s_lan0.%s' % (self.lan_nh, self.tb_params['vxc1-lan0-vlan-id'])

    def test_ipv6_single_inline_router_mode_wan0_to_lan0_tunnel_vlan_and_native_vlan_with_tunnel(self):
        self.systemVxoaIPv6TunnelTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute(
                "subnet %s/64 nexthop %s dir from-wan" % (self.lan_sub, self.lan_nh))  # LAN side route
        self.spsessions[0].execute(
                "subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh))  # WAN side route

    def changeDeployment(self):
        self.step.genStep("Change to single inline router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

        self.step.genStep("Add VLAN interfaces lan0.x and wan0.x.(Existing interfaces are Native VLAN interfaces.)")
        self.spsessions[0].execute('system router rtr1 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-lan0-vlan-ip'], self.lan_nh, self.tb_params['vxc1-lan0-vlan-id']))
        self.spsessions[0].execute('system router rtr3 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-wan0-vlan-ip'], self.wan_nh, self.tb_params['vxc1-wan0-vlan-id']))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)