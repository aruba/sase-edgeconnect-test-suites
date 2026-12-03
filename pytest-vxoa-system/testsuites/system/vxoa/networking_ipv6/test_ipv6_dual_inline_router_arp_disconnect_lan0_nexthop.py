import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_arp_disconnect_lan0_nexthop
]
class TestIPV6DualInlineRouterArpDisconnectLan0Nexthop(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39159:Verify Arp table - Dual Inline Router - LAN0 to WAN0 - Pass-through,LAN1 to WAN1- Pass-through,
               Disconnect LAN0-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.nexthop = self.tb_params['VR17-G1']
        self.interface = 'eth0'
        self.vrs_name = ['VR17']

    def test_ipv6_dual_inline_router_arp_disconnect_lan0_nexthop(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def addSubnets(self):
        self.step.genStep("Add lan side route.")
        self.spsessions[0].execute("subnet ::/0 nexthop %s dir from-wan" % self.nexthop)

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)