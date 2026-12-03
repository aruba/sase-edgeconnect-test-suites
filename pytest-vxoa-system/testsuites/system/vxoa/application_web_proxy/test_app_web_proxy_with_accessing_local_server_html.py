import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_web_proxy_with_accessing_local_server_html
]
class TestWebProxyWithAccessingLocalServerHtml(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41543:ILRM,http header with get <page.html> destined to proxy
    author: Roxanne
    """
    def init(self):
        self.local_domain = ("http://" + lab_credentials.get('ip_1344') + "/test.html")
        self.web_domain = ("https://" + lab_credentials.get('ip_1348') + "/test.html -k")
        self.web_app = self.drive_data['application'][5]
        self.local_app = self.drive_data['application'][3]

    def test_web_proxy_with_accessing_local_server_html(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        #send http
        self.local_app = self.drive_data['application'][5]
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[0], True, True)
        self.abortTraffic()
        #send https
        # https: Received HTTP code 503 from proxy after CONNECT; need start https service
        #http OK
        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)
        self.abortTraffic()

