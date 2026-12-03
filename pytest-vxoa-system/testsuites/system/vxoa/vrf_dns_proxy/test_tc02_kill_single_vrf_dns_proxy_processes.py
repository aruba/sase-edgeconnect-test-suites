import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc02_kill_single_vrf_dns_proxy_processes
]
class TestVrfKilloneDnsProxy(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57030: Testcase to verify that switching off the Proxy in one VRF segment, kills the corresponding proxy process
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]

    def test_tc02_kill_single_vrf_dns_proxy_processes(self):
        self.setdnsproxy(sp=self.sp1, vrf=self.dnsservervrf[1], loopback=self.loopbackint1, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr1, serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain1)
        self.setdnsproxy(sp=self.sp1, vrf=self.dnsservervrf[2], loopback=self.loopbackint2, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr2, serverB_addr=self.dnsserversB_addr2, serverA_domains=self.dnsserversA_domain2, append=True)
        time.sleep(20)
        pids = self.getdnsproxyprocess(sp=self.sp1)
        assert_true(len(pids) == 2, "Number of DNS proxy processes are not equal to number of DNS proxy instances")
        time.sleep(20)
        pid1 = self.getdnsproxyprocess(sp=self.sp1, vrf=self.dnsservervrf[1])
        self.killdnsproxyprocess(sp=self.sp1, process_id=pid1)
        time.sleep(20)
        pid2 = self.getdnsproxyprocess(sp=self.sp1, vrf=self.dnsservervrf[1])
        assert_false(pid1 == pid2, "Required process not killed")
        self.deletednsproxy(sp=self.sp1, vrf=self.dnsservervrf[1])
        self.deletednsproxy(sp=self.sp1, vrf=self.dnsservervrf[2])
