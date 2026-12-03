import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc02_dns_proxy_backhaul_caching_on
]
class TestDnsProxyBackhaulCachingOn(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51382: Test DNS proxy with backhaul and caching on.
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc02_dns_proxy_backhaul_caching_on(self):
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="on", serverB_caching="off", dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com")
        self.systemVxoaDnsProxy(enablednsproxy=False, clear_dns_cache=False, dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com", check_loopback_flow=False)

