import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc08_dns_proxy_pid_with_proxy_config_change
]
class TestDnsProxyPidWithProxyConfigChange(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51388: Test DNS proxy pid should not change with proxy config change (except interface).
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc08_dns_proxy_pid_with_proxy_config_change(self):
        pid1 = self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="off", wildcard_domain=True, dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com")
        pid2 = self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=False, serverA_caching="off", serverB_caching="off", dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com")
        assert_equal(pid1, pid2, "PID changed with new dns proxy config")
