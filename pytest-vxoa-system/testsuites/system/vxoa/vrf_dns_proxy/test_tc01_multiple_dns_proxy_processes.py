import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc01_multiple_dns_proxy_processes
]
class TestVrfMultipleDnsProxy(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57029: Testcase for multiple dns proxy processes on different vrf
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]
        self.src_segment = "Default"
        self.dst_segment = "Default"

    def test_tc01_multiple_dns_proxy_processes(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1], loopback=self.loopbackint1, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr1, serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain1)
        self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[2], loopback=self.loopbackint2, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr2, serverB_addr=self.dnsserversB_addr2, serverA_domains=self.dnsserversA_domain2, append=True)
        time.sleep(20)
        pids = self.getdnsproxyprocess(sp=self.sps[0])
        assert_true(len(pids) == 2, "Number of DNS proxy processes are not equal to number of DNS proxy instances")
        self.deletednsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1])
        self.deletednsproxy(sp=self.sps[0], vrf=self.dnsservervrf[2])
