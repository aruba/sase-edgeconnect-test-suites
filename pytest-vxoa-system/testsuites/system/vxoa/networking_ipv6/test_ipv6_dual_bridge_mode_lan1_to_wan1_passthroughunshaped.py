import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan1_to_wan1_passthroughunshaped
]
class TestIPV6DualBridgeLan1toWan1PassthroughUnshaped(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38984: Dual Brige Mode - LAN1 to WAN1  Pass-Through-Unshaped - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb5', 'tgb2']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip']]
        self.def_tunnel = 'pass-through-unshaped'
        self.def_wan_routing = self.def_tunnel
        self.def_lan_routing = 'BRIDGE'

    def test_ipv6_dual_bridge_lan1_to_wan1_passthroughunshaped(self):
        self.systemVxoaIPv6PassthroughUnshapedTemp()