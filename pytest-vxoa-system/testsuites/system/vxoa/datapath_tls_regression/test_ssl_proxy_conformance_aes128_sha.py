import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_aes128_sha
]
class TestSSLProxyConformance074(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45323: Verification of SSL session establishment with Cipher "AES128-SHA"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['AES128-SHA'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_aes128_sha(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
