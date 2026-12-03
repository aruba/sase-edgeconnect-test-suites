import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan1_to_wan1_tunnel_sub_interface_with_tunnel
]
class TestIPV6DualBridgeLan1toWan1TunnelSubInterfaceWithTunnel(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39004: Dual Brige Mode- LAN1 to WAN1 Tunnel -Sub Interface with tunnel- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxa1']
        self.tgs_name = ['tgb5', 'tga3']
        self.wan_nh = self.tb_params['VR9-G2']
        self.lan_nh = self.tb_params['VR12-G1']
        self.wan_sub = "%s11" % self.tb_params['vxb1-bvi1-ip']
        self.wan_ips = [self.wan_sub, self.tb_params['vxa1-wan1-ip']]
        #self.def_lan_routing = 'BRIDGE'

        self.def_lan_routing = 'nexthop_%s_bvi1' % self.lan_nh
        self.lan_subnet = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]
        self.wan_subnet = re.findall(r'.*::', self.tb_params['tga3-eth1'])[0]

    def test_ipv6_dual_bridge_lan1_to_wan1_tunnel_sub_interface_with_tunnel(self):
        self.systemVxoaIPv6TunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Create sub interface to bvi1")
        self.spsessions[0].execute('interface bvi1:1 ip address %s /64 nexthop %s' % (self.wan_sub, self.wan_nh))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        self.spsessions[0].execute('no interface bvi1:1')

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_subnet, self.lan_nh))  # LAN side route
        self.spsessions[1].execute("subnet %s/64 nexthop %s" % (self.wan_subnet, self.tb_params['VR3_G2']))  # WAN side route
