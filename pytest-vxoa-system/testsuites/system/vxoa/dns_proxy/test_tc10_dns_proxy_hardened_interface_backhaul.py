import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc10_dns_proxy_hardened_interface_backhaul
]
class TestDnsProxyHardenedInterfaceBackhaul(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51390: Test DNS proxy with hardened interface for backhaul
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc10_dns_proxy_hardened_interface_backhaul(self):
        self.wan_fw = {"wan0": "1"}
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="off", dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com", set_wan_firewall=True, resolution_expected=True)
        self.wan_fw = {"wan0": "0"}
        self.systemVxoaDnsProxy(enablednsproxy=False, dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com", set_wan_firewall=True)