import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_cached_proxy_address_verification
]
class TestWebProxyWithCachedProxyAddressVerification(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41492:ILRM,usecase => if dst-ip is in proxy-ip-addresses list, are the new flows classified correctly ?
    author: Roxanne
    """
    def init(self):
        self.web_app = self.drive_data['application'][3]

    def before(self):
        self.enableHttpSnooping()
        self.local_app = self.drive_data['application'][1]
        self.sendTrafficThroughLocalProxyServer()
        time.sleep(10)
        self.sendTrafficThroughLocalProxyServer(False)
        time.sleep(10)
        self.abortTraffic()
        self.checkProxyIPAddressTable()

    def sendTrafficThroughLocalProxyServer(self, isLocal=True):
        self.step.genStep("Send http flow")
        if isLocal:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B -x %s:%s %s &' % (
            self.localproxyhost, self.localproxyport, self.web_domain))
            self.step.genInfo(
                'curl --limit-rate 10B -x %s:%s %s' % (self.localproxyhost, self.localproxyport, self.web_domain))
            # command: 'curl -x <redacted-ip>:3128 www.baidu.com'
        else:
            self.tgb['tgsess'].execute(
                'nohup curl --limit-rate 10B -x %s:%s %s &' % (self.webproxyhost, self.webproxyport, self.local_domain))
            self.step.genInfo(
                'curl --limit-rate 10B -x %s:%s %s' % (self.webproxyhost, self.webproxyport, self.local_domain))
        time.sleep(3)

    def test_app_web_proxy_with_cached_proxy_address_verification(self):
        self.local_app = self.drive_data['application'][1]
        self.systemVxoaAppWebProxyTemp()