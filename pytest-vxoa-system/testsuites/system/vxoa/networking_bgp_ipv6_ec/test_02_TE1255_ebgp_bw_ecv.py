import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_bw_ec_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6_ec,
    pytest.mark.test_02_TE1255_ebgp_bw_ecv
]
class test_02_TE1255_ebgp_bw_ecv(system_vxoa_bgp_ipv6_bw_ec_temp, TestCase):
    """
    Bring up IPv6 eBGP between ecva1 and ecva2

    Testbed: FWZSelfGenRegressionTestBed
    Category/group: Routing
    Feature: BGP IPv6
    CFD/TestEscape: TE-1255
    author: selvarajan
    Steps:
        1)Configure eBGP between ECVA1 and ECVA2 on lan1 interface.
        2)Verify BGP state is established.
    """

    def init(self):
        self.sp1_ip = self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0]
        self.sp2_ip = self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0]
        self.exp_sp1_bgp_peers = [self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0]]
        self.exp_sp2_bgp_peers = [self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0]]
        self.sp1_asn = 200
        self.sp2_asn = 300

    def test_02_TE1255_ebgp_bw_ecv(self):
        self.systemVxoaBgpIPv6()
