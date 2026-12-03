import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc12_vrf_dns_proxy_config_change_with_loopback
]
class TestVrfConfigChangeDnsProxy(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57040: Testcase to verify that config change in vrf dns proxy with loopback should change pid
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]

    def test_tc12_vrf_dns_proxy_config_change_with_loopback(self):
        self.setdnsproxy(sp=self.sp1, vrf=self.dnsservervrf[1], loopback=self.loopbackint1, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr1, serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain1)
        time.sleep(20)
        pid1 = self.getdnsproxyprocess(sp=self.sp1, vrf=self.dnsservervrf[1])
        self.setdnsproxy(sp=self.sp1, vrf=self.dnsservervrf[1], loopback=self.loopbackint3, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr1, serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain1)
        time.sleep(20)
        pid2 = self.getdnsproxyprocess(sp=self.sp1, vrf=self.dnsservervrf[1])
        assert_false(pid1 == pid2, "process id not changed after reconfiguring dns proxy with different loopback")
        self.deletednsproxy(sp=self.sp1, vrf=self.dnsservervrf[1])
