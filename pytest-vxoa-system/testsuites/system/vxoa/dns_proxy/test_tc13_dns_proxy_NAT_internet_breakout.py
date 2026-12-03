import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc13_dns_proxy_NAT_internet_breakout,
    pytest.mark.skip()
]
class TestDnsProxyNATInternetBreakout(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51393: Test DNS proxy with NAT for internet breakout. BUG:VXOA-51232
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc13_dns_proxy_NAT_internet_breakout(self):
        self.error = "connection timed out"
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="off", dns_ip=(lab_credentials.get('ip_0385')), domain="google.com", set_nat=True, expected_nat_flow=True, resolution_expected=False, check_loopback_flow=False)
        self.deleteNAT(sps=[self.sp])
        self.systemVxoaDnsProxy(enablednsproxy=False, dns_ip=(lab_credentials.get('ip_0385')), domain="google.com", resolution_expected=True)
        self.error = "server can't find"
