import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_zz_vrf_dns_proxy_teardown
]
class TestVrfDnsProxyTeardown(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57044: Clear configurations done for vrf dns proxy.
    author: srath
    """

    def test_zz_vrf_dns_proxy_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()