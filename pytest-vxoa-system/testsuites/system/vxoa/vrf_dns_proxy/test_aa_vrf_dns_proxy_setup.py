import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_aa_vrf_dns_proxy_setup
]
class TestVrfDnsProxySetup(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57028: Setup for vrf dns proxy testcases.
    author: srath
    """
    def test_aa_vrf_dns_proxy_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.add_zones(zones=[self.dns_proxy_zones[1], self.dns_proxy_zones[2]])
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        loopback_data = {
            self.loopbackint0: {
                "admin": 'true',
                "ipaddr": self.loopbackip0,
                "nmask": self.loopbackmask0,
                "label": "",
                "zone": self.loopbackzone0,
                "vrf_id": self.loopbackvrf0},
            self.loopbackint1: {
                "admin": 'true',
                "ipaddr": self.loopbackip1,
                "nmask": self.loopbackmask1,
                "label": "",
                "zone": self.loopbackzone1,
                "vrf_id": self.loopbackvrf1},
            self.loopbackint2: {
                "admin": 'true',
                "ipaddr": self.loopbackip2,
                "nmask": self.loopbackmask2,
                "label": "",
                "zone": self.loopbackzone2,
                "vrf_id": self.loopbackvrf2},
            self.loopbackint3: {
                "admin": 'true',
                "ipaddr": self.loopbackip3,
                "nmask": self.loopbackmask3,
                "label": "",
                "zone": self.loopbackzone3,
                "vrf_id": self.loopbackvrf3}
        }
        self.addloopback_vrf(sps=[self.sps[0]], multiple=True, loopback_data=loopback_data)