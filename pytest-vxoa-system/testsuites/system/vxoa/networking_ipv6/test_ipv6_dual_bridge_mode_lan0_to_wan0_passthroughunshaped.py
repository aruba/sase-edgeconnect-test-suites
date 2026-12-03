import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan0_to_wan0_passthroughunshaped
]
class TestIPV6DualBridgeLan0toWan0PassthroughUnshaped(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38983: Dual Brige Mode - LAN0 to WAN0  Pass-Through-Unshaped - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb4', 'tgb1']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip']]
        self.def_tunnel = 'pass-through-unshaped'
        self.def_wan_routing = self.def_tunnel
        self.def_lan_routing = 'BRIDGE'

    def test_ipv6_dual_bridge_lan0_to_wan0_passthroughunshaped(self):
        self.systemVxoaIPv6PassthroughUnshapedTemp()