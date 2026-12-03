import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_dns_resolver,
    pytest.mark.test_aa_vrf_dns_resolver_setup
]
class TestVrfDnsProxySetup(SystemVxoaVrfDNSResolverTemp, TestCase):
    """
    VXOA-: Setup for vrf dns resolver testcases.
    author: mchavda
    """
    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = [self.all_segments[0], self.all_segments[1], self.all_segments[2]]
        self.vrf_blue = self.all_segments[0]
        self.vrf_red = self.all_segments[1]
        self.vrf_green = self.all_segments[2]
        self.zones = ["Default", "Default", "Default"]

    def test_aa_vrf_dns_resolver_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrf_blue,
                                   dst_segment="Default", action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrf_red,
                                   dst_segment="Default", action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrf_green,
                                   dst_segment="Default", action="allow")
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
