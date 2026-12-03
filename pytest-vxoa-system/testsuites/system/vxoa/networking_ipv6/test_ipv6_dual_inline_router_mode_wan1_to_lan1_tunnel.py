import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_wan1_to_lan1_tunnel
]
class TestIPV6DualInlineRouterWan1toLan1Tunnel(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39216: Dual Inline Router Mode - WAN1 to LAN1 - Tunnel- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga3', 'tgc5']
        self.wan_nh = self.tb_params['VR15-G2']
        self.lan_nh = self.tb_params['VR18-G1']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip'], self.tb_params['vxa1-wan1-ip']]
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tga3-eth1'])[0]


    def test_ipv6_dual_inline_router_mode_wan1_to_lan1_tunnel(self):
        self.systemVxoaIPv6TunnelTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-wan" % (self.lan_sub, self.lan_nh))  # LAN side route
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh))  # WAN side route