import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp_usecase,
    pytest.mark.test_aa_vrf_proxy_arp_usecase_setup
]
class TestVrfProxyARPSetup(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Setup for vrf proxy ARP usecase test cases.
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def test_aa_vrf_proxy_arp_usecase_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1, label_update=True) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2, label_update=True) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.addFirewallZones(zone='red')
