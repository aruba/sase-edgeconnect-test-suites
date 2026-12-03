import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan1_to_wan1_passthrough
]
class TestIPV6DualBridgeLan1toWan1Passthrough(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38978: Dual Brige Mode - LAN1 to WAN1 - Pass-Through - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb5', 'tgb2']
        self.wan_nh = self.tb_params['VR9-G2']
        self.lan_nh = self.tb_params['VR12-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip']]
        self.def_tunnel = 'nexthop_%s_bvi1' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = self.pass_through
        self.def_lan_routing = self.bridge
        self.cus_wan_routing = self.cus_tunnel

    def test_ipv6_dual_bridge_lan1_to_wan1_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()