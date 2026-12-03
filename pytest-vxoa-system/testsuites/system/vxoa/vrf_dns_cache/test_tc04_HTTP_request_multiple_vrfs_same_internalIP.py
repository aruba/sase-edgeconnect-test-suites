import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_cache,
    pytest.mark.test_tc04_HTTP_request_multiple_vrfs_same_internalIP
]
class TestVrfMultipleHTTPsameIPDnsCache(SystemVxoaVrfDNSCacheTemp, TestCase):
    """
    VXOA-57314: Testcase for HTTP requests on multiple vrfs with same internal IP
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]
        self.change_interfaces = [self.change_interface[0]]
        self.changed_ips = [self.change_interface[1]]
        self.old_ips = [self.old_interface[1]]
        self.src_segment = "Default"
        self.dst_segment = "Default"

    def test_tc04_HTTP_request_multiple_vrfs_same_internalIP(self):
        try:
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            # Doing the changes in appliance interface and TG for having dupliccate IP
            self.update_deployment_profile(self.sp2, all_update=False, ip_update=True, interfaces=self.change_interfaces, ips=self.changed_ips)
            self.set_tg_interface_ip(tg=self.change_TG[0], int=self.change_TG[1], ip=self.change_TG[2], mask="255.255.255.0")
            self.add_tg_route(tg=self.change_TG[0], target_network=self.change_TG[4], mask=self.change_TG[5], gw=self.change_TG[3], dev=self.change_TG[1])
            # Steps to verify DNS traffic
            self.flush_dns_Cache(sp=self.sp1)
            self.add_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[0])
            time.sleep(30)
            self.verify_HTTPS_Traffic(tg=self.traffic_src[0], domain=self.cache_domains[0], https=False)
            self.add_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[0])
            self.verify_HTTPS_Traffic(tg=self.traffic_src[1], domain=self.cache_domains[2], https=False)
            time.sleep(20)
            self.check_dns_Cache_entry(sp=self.sp1, domain=self.cache_domains[0], vrf="blue")
            self.check_dns_Cache_entry(sp=self.sp1, domain=self.cache_domains[2], vrf="red")
        finally:
            #reverting the changes in appliance interface and TG
            self.update_deployment_profile(self.sp2, all_update=False, ip_update=True, interfaces=self.change_interfaces, ips=self.old_ips)
            self.set_tg_interface_ip(tg=self.change_TG[0], int=self.change_TG[1], ip=self.old_TG[2], mask="255.255.255.0")
            self.add_tg_route(tg=self.change_TG[0], target_network=self.change_TG[4], mask=self.change_TG[5], gw=self.old_TG[3], dev=self.change_TG[1])
            self.remove_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[0])
            self.remove_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[0])
