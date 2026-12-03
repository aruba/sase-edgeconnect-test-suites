import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_flat_dual_inline_router_arp_disconnect_lan1_nexthop
]
class TestIPV6FlatDualInlineRouterArpDisconnectWan1Nexthop(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39164:Verify Arp table - Flat Dual Inline Router - LAN0 to WAN0 - Pass-through,LAN1 to WAN1- Pass-through,
               Disconnect LAN1-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['ecvd']
        self.nexthop = self.tb_params['TG4_DPIPV6']
        self.interface = 'eth1'
        self.tgs_name = ['tgd']

    def test_ipv6_flat_dual_inline_router_arp_disconnect_lan1_nexthop(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def restore(self):
        self.adminDownTGWanemInterface(self.tgs[0]['tgsess'], self.nexthop, down=False)