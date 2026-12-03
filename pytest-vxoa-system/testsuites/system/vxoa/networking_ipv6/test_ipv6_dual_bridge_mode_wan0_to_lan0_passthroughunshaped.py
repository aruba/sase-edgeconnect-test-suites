import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_wan0_to_lan0_passthroughunshaped
]
class TestIPV6DualBridgeWan0toLan0PassthroughUnshaped(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38516: Dual Brige Mode - WAN0 to LAN0  Pass-Through-Unshaped - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb1', 'tgb4']
        self.def_tunnel = 'pass-through-unshaped'
        self.def_wan_routing = self.def_tunnel
        self.def_lan_routing = self.bridge

    def test_ipv6_dual_bridge_wan0_to_lan0_passthroughunshaped(self):
        self.systemVxoaIPv6PassthroughUnshapedTemp()