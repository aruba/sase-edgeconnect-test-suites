import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_arp_disconnect_wan1_nexthop
]
class TestIPV6DualBridgeArpDisconnectWan1Nexthop(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-38964:Verify Arp table - Dual Brige - LAN0 to WAN0,LAN1 to WAN1- Pass-through,LAN1 to WAN1- Pass-through,
               Disconnect WAN1-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.nexthop = self.tb_params['VR9-G2']
        self.interface = 'eth1'
        self.vrs_name = ['VR9']

    def test_ipv6_dual_bridge_arp_disconnect_wan1_nexthop(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
