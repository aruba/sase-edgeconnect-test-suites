import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_by_clearing_cached_proxy_address_table_with_existing_detected_flow
]
class TestWebProxyByClearingCachedProxyAddressWithExistingDetectedFlow(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41513:ILRM,clear proxy-ip-addresses list and check the application name , "Web Proxy Detected" flag for existing flows
    author: Roxanne
    """
    def init(self):
        pass

    def test_app_web_proxy_by_clearing_cached_proxy_address_table_with_existing_detected_flow(self):
        self.local_app=self.drive_data['application'][3]
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], True, True)

        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)

        self.checkProxyIPAddressTable()
        self.clearProxyAddress()

        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], True, True)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)

        self.abortTraffic()