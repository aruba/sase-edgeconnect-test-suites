import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_wan1_to_lan1_tunnel
]
class TestIPV6DualBridgeWan1toLan1Tunnel(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39024: Dual Brige - WAN1 to LAN1 - Tunnel- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxa1']
        self.tgs_name = ['tga3', 'tgb5']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip'], self.tb_params['vxa1-wan1-ip']]
        #self.def_lan_routing = 'BRIDGE'

        self.lan_nh = self.tb_params['VR12-G1']
        self.wan_nh = self.tb_params['VR3_G2']
        self.def_lan_routing = 'nexthop_%s_bvi1' % self.lan_nh
        self.lan_subnet = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]
        self.wan_subnet = re.findall(r'.*::', self.tb_params['tga3-eth1'])[0]

    def test_ipv6_dual_bridge_wan1_to_lan1_tunnel(self):
        self.systemVxoaIPv6TunnelTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_subnet, self.lan_nh))  # LAN side route
        self.spsessions[1].execute("subnet %s/64 nexthop %s" % (self.wan_subnet, self.wan_nh))  # WAN side route
