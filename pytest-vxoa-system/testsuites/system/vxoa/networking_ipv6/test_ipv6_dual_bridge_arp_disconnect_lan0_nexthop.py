import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_arp_disconnect_lan0_nexthop
]
class TestIPV6DualBridgeArpDisconnectLan0Nexthop(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-38965:Verify Arp table - Dual Brige - LAN0 to WAN0,LAN1 to WAN1- Pass-through,LAN1 to WAN1- Pass-through,
               Disconnect LAN0-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.nexthop = self.tb_params['VR11-G1']
        self.interface = 'eth0'
        self.vrs_name = ['VR11']

    def test_ipv6_dual_bridge_arp_disconnect_lan0_nexthop(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def addSubnets(self):
        # Format: subnet ::/0 nexthop <redacted-ip>
        self.step.genStep("Add lan side route.")
        self.spsessions[0].execute(("subnet ::/0 nexthop %s dir from-wan") % self.nexthop)

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
