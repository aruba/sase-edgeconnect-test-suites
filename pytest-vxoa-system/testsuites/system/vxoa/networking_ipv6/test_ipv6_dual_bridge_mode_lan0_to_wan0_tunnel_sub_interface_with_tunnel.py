import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan0_to_wan0_tunnel_sub_interface_with_tunnel
]
class TestIPV6DualBridgeLan0toWan0TunnelSubInterfaceWithTunnel(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39003: Dual Brige Mode- LAN0 to WAN0 Tunnel -Sub Interface with tunnel- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxa1']
        self.tgs_name = ['tgb4', 'tga1']
        self.wan_nh = self.tb_params['VR8-G2']
        self.lan_nh = self.tb_params['VR11-G1']
        self.wan_sub = "%s11" % self.tb_params['vxb1-bvi0-ip']
        self.wan_ips = [self.wan_sub, self.tb_params['vxa1-wan0-ip']]
        self.lan_subnet = re.findall(r'.*::', self.tb_params['tgb4-eth1'])[0]
        self.wan_subnet = re.findall(r'.*::', self.tb_params['tga1-eth1'])[0]
        # self.def_lan_routing = 'BRIDGE'
        self.def_lan_routing = 'nexthop_%s_bvi0' % self.lan_nh

    def test_ipv6_dual_bridge_lan0_to_wan0_tunnel_sub_interface_with_tunnel(self):
        self.systemVxoaIPv6TunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Create sub interface to bvi0")
        self.spsessions[0].execute('interface bvi0:1 ip address %s /64 nexthop %s' % (self.wan_sub, self.wan_nh))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        self.spsessions[0].execute('no interface bvi0:1')

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_subnet, self.lan_nh))  # LAN side route
        self.spsessions[1].execute(
            "subnet %s/64 nexthop %s" % (self.wan_subnet, self.tb_params['VR1-G2']))  # WAN side route
