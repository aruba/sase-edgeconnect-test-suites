import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_cache,
    pytest.mark.test_tc07_HTTPs_request_multiple_vrfs_same_externalP
]
class TestVrfmultipleVrfsameExternal(SystemVxoaVrfDNSCacheTemp, TestCase):
    """
    VXOA-57317: Testcase for HTTPs requests on multiple vrfs with same external IP
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue", "red"]
        self.zones = ["Default","Default"]

    def test_tc07_HTTPs_request_multiple_vrfs_same_externalP(self):
        try:
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="blue", dst_segment="Default", action="allow")
            self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="red", dst_segment="Default", action="allow")
            self.add_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[5])
            self.add_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[5])
            self.flush_dns_Cache(sp=self.sp1)
            time.sleep(30)
            self.verify_HTTPS_Traffic(tg=self.traffic_src[0], domain=self.cache_domains[1], https=True)
            self.verify_HTTPS_Traffic(tg=self.traffic_src[1], domain=self.cache_domains[1], https=True)
            time.sleep(20)
            self.check_dns_Cache_entry(sp=self.sp1, domain=self.cache_domains[1], vrf="Default")
        finally:
            self.remove_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[5])
            self.remove_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[5])