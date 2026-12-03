import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc09_dns_proxy_hardened_interface_internet_breakout
]
class TestDnsProxyHardenedInterfaceInternetBreakout(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51389: Test DNS proxy with hardened interface for internet breakout
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc09_dns_proxy_hardened_interface_internet_breakout(self):
        self.wan_fw = {"wan1": "1"}
        time.sleep(10) # waiting for fw state to be changed
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="off", dns_ip=(lab_credentials.get('ip_0385')), domain="google.com", set_wan_firewall=True, resolution_expected=False)
        self.wan_fw = {"wan1": "3"}
        time.sleep(10) # waiting for fw state to be changed
        self.systemVxoaDnsProxy(enablednsproxy=False, dns_ip=(lab_credentials.get('ip_0385')), domain="google.com", set_wan_firewall=True)
