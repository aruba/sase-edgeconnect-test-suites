import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc01_dns_proxy_internet_breakout_caching_on
]
class TestDnsProxyInternetBreakoutCachingOn(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51381: Test DNS proxy with internet breakout and caching on.
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc01_dns_proxy_internet_breakout_caching_on(self):
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="on", dns_ip=(lab_credentials.get('ip_0385')), domain="google.com")
        self.systemVxoaDnsProxy(enablednsproxy=False, clear_dns_cache=False, dns_ip=(lab_credentials.get('ip_0385')), domain="google.com", check_loopback_flow=False)