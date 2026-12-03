import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_cache,
    pytest.mark.test_tc01_DNS_request_multiple_vrfs_same_domain
]
class TestVrfMultipleDnsCache(SystemVxoaVrfDNSCacheTemp, TestCase):
    """
    VXOA-57311: Testcase for dns requests on multiple vrfs with same domain name
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]

    def test_tc01_DNS_request_multiple_vrfs_same_domain(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.flush_dns_Cache(sp=self.sp1)
        time.sleep(30)
        self.verify_dns_traffic(tg=self.traffic_src[0], domain=self.cache_domains[0], expected_ip=self.dst_ip[0], name_server=self.dst_ip[0])
        self.verify_dns_traffic(tg=self.traffic_src[1], domain=self.cache_domains[0], expected_ip=self.dst_ip[1], name_server=self.dst_ip[1])
        time.sleep(20)
        self.check_dns_Cache_entry(sp=self.sp1, domain=self.cache_domains[0], vrf="blue")
        self.check_dns_Cache_entry(sp=self.sp1, domain=self.cache_domains[0], vrf="red")