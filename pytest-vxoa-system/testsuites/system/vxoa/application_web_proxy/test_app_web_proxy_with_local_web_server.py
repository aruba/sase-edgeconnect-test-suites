import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_local_web_server
]
class TestWebProxyWithLocalWebServer(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41501:ILRM,check behavior if the website is accessed using ip address (http://<redacted-ip>, https://<redacted-ip>)
    author: Roxanne
    """
    def init(self):
        self.local_domain = self.drive_data['domain'][0]
        self.local_app = self.drive_data['application'][0]

    def test_app_web_proxy_with_local_web_server(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        #send http
        self.sendTrafficThroughLocalProxyServer()

        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[0], True, True)
        self.abortTraffic()

        self.local_domain = self.drive_data['domain'][3]
        #send https
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[0], True, True)
        self.abortTraffic()

