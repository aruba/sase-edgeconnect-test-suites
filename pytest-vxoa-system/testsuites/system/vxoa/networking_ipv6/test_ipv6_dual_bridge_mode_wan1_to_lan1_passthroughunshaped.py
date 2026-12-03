import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_wan1_to_lan1_passthroughunshaped
]
class TestIPV6DualBridgeWan1toLan1PassthroughUnshaped(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38517: Dual Brige Mode - WAN1 to LAN1  Pass-Through-Unshaped - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb2', 'tgb5']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip']]
        self.def_tunnel = 'pass-through-unshaped'
        self.def_wan_routing = self.def_tunnel
        self.def_lan_routing = self.bridge

    def test_ipv6_dual_bridge_wan1_to_lan1_passthroughunshaped(self):
        self.systemVxoaIPv6PassthroughUnshapedTemp()