import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_flow_reclassification
]
class TestWebProxyWithFlowReclassification(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41529:ILRM,check interaction with auto flow re-classification
    author: Roxanne
    """
    def init(self):
        self.local_app = self.drive_data['application'][0]
        pass

    def test_app_web_proxy_with_flow_reclassification(self):
        self.systemVxoaAppWebProxyTemp()

