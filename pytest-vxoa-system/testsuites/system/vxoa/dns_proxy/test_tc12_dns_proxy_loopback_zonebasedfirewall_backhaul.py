import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc12_dns_proxy_loopback_zonebasedfirewall_backhaul
]
class TestDnsProxyLoopbackZonebasedfirewallBackhaul(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51392: Test DNS proxy with loopback interface firewall zone for backhaul
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc12_dns_proxy_loopback_zonebasedfirewall_backhaul(self):
        self.loopbackzone = 1
        self.error = "connection timed out"
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="off", dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com", addloopback=True, resolution_expected=False, check_loopback_flow=False)
        self.loopbackzone = 0
        self.systemVxoaDnsProxy(enablednsproxy=True, dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com", addloopback=True, resolution_expected=True)
        self.error = "server can't find"
