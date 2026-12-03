import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_configuration_verification
]
class TestWebProxyConfigurationVerification(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41499:ILRM,check "Web Proxy Detected" flag for http proxy flow
    author: Roxanne
    """
    def init(self):
        self.dis_app = self.drive_data['application'][2]
        self.local_app = self.drive_data['application'][3]

    def test_app_web_proxy_configuration_verification(self):
        self.systemVxoaAppWebProxyTemp()
        self.enableHttpSnooping(False)
        self.clearFlows()
        time.sleep(200)
        self.sendTrafficThroughLocalProxyServer()
        self.local_app = self.drive_data['application'][0]
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], False, True)
        self.abortTraffic()
        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.dis_app, self.webproxyhost, self.webproxyport, self.sps[1], False, True)
        self.abortTraffic()
