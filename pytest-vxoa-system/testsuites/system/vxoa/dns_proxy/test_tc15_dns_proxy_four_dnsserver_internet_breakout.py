import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc15_dns_proxy_four_dnsserver_internet_breakout
]
class TestDnsProxyFourDnsserverInternetBreakout(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51395: Test DNS proxy with internet breakout and four dns servers.
    Verifies that it resolves with two dns servers first and attempt other two dns servers if no response from first two.
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc15_dns_proxy_four_dnsserver_internet_breakout(self):
        self.setdnsproxy(sps=[self.sp], serverB_addr=(lab_credentials.get('ip_1095') + "," + lab_credentials.get('ip_2952') + ",192.192.192.192," + lab_credentials.get('ip_0385')))
        self.systemVxoaDnsProxy(enablednsproxy=False, clear_dns_cache=False, dns_ip=(lab_credentials.get('ip_0385')), domain="google.com")