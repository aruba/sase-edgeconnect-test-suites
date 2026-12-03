import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_cache,
    pytest.mark.test_tc02_HTTP_request_multiple_vrfs_same_domain
]
class TestVrfMultipleDnsCache(SystemVxoaVrfDNSCacheTemp, TestCase):
    """
    VXOA-57312: Testcase for http requests on multiple vrfs with same domain name
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]
        self.src_segment = "Default"
        self.dst_segment = "Default"

    def test_tc02_HTTP_request_multiple_vrfs_same_domain(self):
        try:
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.flush_dns_Cache(sp=self.sp1)
            time.sleep(30)
            self.add_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[0])
            self.verify_HTTPS_Traffic(tg=self.traffic_src[0], domain=self.cache_domains[0], https=False)
            self.add_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[1])
            self.verify_HTTPS_Traffic(tg=self.traffic_src[1], domain=self.cache_domains[0], https=False)
            time.sleep(20)
            self.check_dns_Cache_entry(sp=self.sp1, domain=self.cache_domains[0], vrf="blue")
            self.check_dns_Cache_entry(sp=self.sp1, domain=self.cache_domains[0], vrf="red")
        finally:
            self.remove_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[0])
            self.remove_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[1])