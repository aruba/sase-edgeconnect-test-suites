import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_dns_cache,
    pytest.mark.test_zz_vrf_dns_cache_teardown
]
class TestVrfDnsCacheTeardown(SystemVxoaVrfDNSCacheTemp, TestCase):
    """
    VXOA-57318: Clear configurations done for vrf dns cache.
    author: srath
    """

    def test_zz_vrf_dns_cache_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.add_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[5])
        self.add_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[5])