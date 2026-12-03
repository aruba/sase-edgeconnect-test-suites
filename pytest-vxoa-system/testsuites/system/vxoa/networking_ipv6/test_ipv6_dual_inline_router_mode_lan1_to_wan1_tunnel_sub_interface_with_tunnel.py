import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_lan1_to_wan1_tunnel_sub_interface_with_tunnel
]
class TestIPV6DualInlineLan1toWan1TunnelSubInterfaceWithTunnel(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39196: Dual Inline Mode- LAN1 to WAN1 Tunnel -Sub Interface with tunnel- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tgc5', 'tga3']
        self.wan_nh = self.tb_params['VR15-G2']
        self.lan_nh = self.tb_params['VR18-G1']
        self.wan_sub = "%s11" % self.tb_params['vxc1-wan1-ip']
        self.lan_sub = "%s11" % self.tb_params['vxc1-lan1-ip']
        self.wan_ips = [self.wan_sub, self.tb_params['vxa1-wan1-ip']]
        self.lan_subnet = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_subnet = re.findall(r'.*::', self.tb_params['tga3-eth1'])[0]
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh

    def test_ipv6_dual_inline_router_mode_lan1_to_wan1_tunnel_sub_interface_with_tunnel(self):
        self.systemVxoaIPv6TunnelTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-wan" % (self.lan_subnet, self.lan_nh))  # LAN side route
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-lan" % (self.wan_subnet, self.wan_nh))  # WAN side route

    def changeDeployment(self):
        self.step.genStep("Create sub interface to lan1 and wan1")
        self.spsessions[0].execute('system router rtr2 ip %s /64 nexthop %s vlan 0' % (self.lan_sub, self.lan_nh))
        self.spsessions[0].execute('system router rtr4 ip %s /64 nexthop %s vlan 0' % (self.wan_sub, self.wan_nh))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr2", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
