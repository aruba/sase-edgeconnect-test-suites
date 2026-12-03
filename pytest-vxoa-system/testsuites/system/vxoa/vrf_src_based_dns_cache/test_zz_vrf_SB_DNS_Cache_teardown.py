import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_learn_src_based_dns_cache,
    pytest.mark.test_zz_vrf_SB_DNS_Cache_teardown
]
class TestVrfSrcBasedDnsCacheTeardown(SystemVxoaVrfSrcBasedDNSCacheTemp, TestCase):
    """
    Clear configurations done for vrf src based dns cache.
    author: mchavda
    """

    def test_zz_vrf_SB_DNS_Cache_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.remove_nameserver_tg(tg=self.traffic_src1, nameserver=self.dst_ip_localdns[2])
        self.remove_nameserver_tg(tg=self.traffic_src1, nameserver=self.dst_ip_localdns[1])
        self.remove_nameserver_tg(tg=self.traffic_src1, nameserver=self.dst_ip_localdns[0])
        self.remove_nameserver_tg(tg=self.traffic_src2, nameserver=self.dst_ip_localdns[2])
        self.remove_nameserver_tg(tg=self.traffic_src2, nameserver=self.dst_ip_localdns[1])
        self.remove_nameserver_tg(tg=self.traffic_src2, nameserver=self.dst_ip_localdns[0])
        self.remove_nameserver_tg(tg=self.traffic_src3, nameserver=self.dst_ip_localdns[2])
        self.remove_nameserver_tg(tg=self.traffic_src3, nameserver=self.dst_ip_localdns[1])
        self.remove_nameserver_tg(tg=self.traffic_src3, nameserver=self.dst_ip_localdns[0])