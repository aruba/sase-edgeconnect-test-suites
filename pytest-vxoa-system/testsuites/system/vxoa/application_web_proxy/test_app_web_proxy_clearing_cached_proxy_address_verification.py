import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_clearing_cached_proxy_address_verification
]
class TestWebProxyWithoutCachedProxyAddressVerification(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41514:ILRM,clear proxy-ip-addresses list and check the new flows
    author: Roxanne
    """
    def init(self):
        self.local_app = self.drive_data['application'][3]
        pass

    def before(self):
        self.enableHttpSnooping()
        self.clearProxyAddress()

    def test_app_web_proxy_clearing_cached_proxy_address_verification(self):
        self.systemVxoaAppWebProxyTemp()