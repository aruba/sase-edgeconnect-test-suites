import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc07_dns_proxy_wildcard_domain_support
]
class TestDnsProxyWildcardDomainSupport(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51387: Test DNS proxy with wildcard domain support.
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc07_dns_proxy_wildcard_domain_support(self):

        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="off", wildcard_domain=True, dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com")
        self.systemVxoaDnsProxy(enablednsproxy=False, dns_ip=(lab_credentials.get('ip_1580')), domain="abc.sp.com")
