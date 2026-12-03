import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_flat_dual_inline_router_arp_disconnect_wan0_nexthop
]
class TestIPV6FlatDualInlineRouterArpDisconnectWan0Nexthop(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39161:Verify Arp table - Flat Dual Inline Router - LAN0 to WAN0 - Pass-through,LAN1 to WAN1- Pass-through,
               Disconnect WAN0-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['ecvd']
        self.nexthop = self.tb_params['WANEM_DPIP3V6']
        self.interface = 'eth3'

    def test_ipv6_flat_dual_inline_router_arp_disconnect_wan0_nexthop(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def restore(self):
        self.adminDownTGWanemInterface(self.wanemsession, self.nexthop, down=False)