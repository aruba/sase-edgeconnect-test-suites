import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_tc17_dns_proxy_liveliness_alarm_check,
    pytest.mark.skip()
]
class TestDnsProxyLivelinessAlarmCheck(SystemVxoaDNSProxyTemp, TestCase):
    """
    VXOA-51397: Test DNS proxy liveliness kicks-in with alarm when dns proxy is disabled
    author: srath
    """

    def init(self):

        self.ports=['53']
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.flow_count = 1
        self.sp = self.sps[2]

    def test_tc17_dns_proxy_liveliness_alarm_check(self):
        self.systemVxoaDnsProxy(enablednsproxy=True, clear_dns_cache=True, serverA_caching="off", serverB_caching="off", dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com")
        self.killdnsproxyprocess(sps=[self.sp])
        self.checkalarm(sp=self.sp, expected_alarm=1)
        time.sleep(30)  # DNS process should start in few seconds
        self.checkdnsproxyprocess(sps=[self.sp])
        self.checkalarm(sp=self.sp, expected_alarm=0)  # Alarm should be cleared
        self.systemVxoaDnsProxy(enablednsproxy=False, clear_dns_cache=False, dns_ip=(lab_credentials.get('ip_1580')), domain="autofeat.sp.com")
