import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_dns_cache,
    pytest.mark.test_aa_vrf_dns_cache_setup
]
class TestVrfDnsProxySetup(SystemVxoaVrfDNSCacheTemp, TestCase):
    """
    VXOA-57310: Setup for vrf dns cache testcases.
    author: srath
    """
    def test_aa_vrf_dns_cache_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
