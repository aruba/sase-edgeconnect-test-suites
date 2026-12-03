import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_arp_disconnect_wan0_nexthop
]
class TestIPV6DualInlineRouterArpDisconnectWan0Nexthop(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39157:Verify Arp table - Dual Inline Router - LAN0 to WAN0 - Pass-through,LAN1 to WAN1- Pass-through,
               Disconnect WAN0-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.nexthop = self.tb_params['VR14-G2']
        self.interface = 'eth1'
        self.vrs_name = ['VR14']

    def test_ipv6_dual_inline_router_arp_disconnect_wan0_nexthop(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)