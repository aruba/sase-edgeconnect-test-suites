import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_bw_ec_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6_ec,
    pytest.mark.test_04_TE1255_ebgp_bfd_bw_ecv
]
class test_04_TE1255_ebgp_bfd_bw_ecv(system_vxoa_bgp_ipv6_bw_ec_temp, TestCase):
    """
    Bring up IPv6 eBGP with BFD between ECV's

    Testbed: FWZSelfGenRegressionTestBed
    Category/group: Routing
    Feature: BGP IPv6
    CFD/TestEscape: TE-1255
    author: selvarajan
    Steps:
        1)Enable BFD globally.
        2)Configure eBGP between ECVA1 and ECVA2 with BFD on lan1 interface.
        3)Verify BGP state is established.
    """

    def init(self):
        self.sp1_ip = self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0]
        self.sp2_ip = self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0]
        self.exp_sp1_bgp_peers = [self.drive_data['ecva2_lan1_ipv6'][0].split("/")[0]]
        self.exp_sp2_bgp_peers = [self.drive_data['ecva1_lan1_ipv6'][0].split("/")[0]]
        self.sp1_asn = 200
        self.sp2_asn = 300
        self.peer_bfd_desired = True
        self.peer_sp_bfd_desired = True


    def test_04_TE1255_ebgp_bfd_bw_ecv(self):
        self.enable_bfd_globally(self.ecva1)
        self.enable_bfd_globally(self.ecva2)
        self.systemVxoaBgpIPv6()
