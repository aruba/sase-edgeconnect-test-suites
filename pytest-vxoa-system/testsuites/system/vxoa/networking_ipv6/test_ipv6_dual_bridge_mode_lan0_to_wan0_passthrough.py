import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan0_to_wan0_passthrough
]
class TestIPV6DualBridgeLan0toWan0Passthrough(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38977: Dual Brige - LAN0 to WAN0 - Pass-Through - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb4', 'tgb1']
        self.wan_nh = self.tb_params['VR8-G2']
        self.lan_nh = self.tb_params['VR11-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip']]
        self.def_tunnel = 'nexthop_%s_bvi0' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = self.pass_through
        self.def_lan_routing = self.bridge
        self.cus_wan_routing = self.cus_tunnel

    def test_ipv6_dual_bridge_lan0_to_wan0_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()