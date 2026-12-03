import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc18_dns_proxy_reboot
]
class TestDnsProxyReboot(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51398: Test DNS proxy with Reboot.
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc18_dns_proxy_reboot(self):
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="on", dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com", rebootapp=True)
        self.systemVxoaDnsProxy(enablednsproxy=False, clear_dns_cache=False, dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com")

