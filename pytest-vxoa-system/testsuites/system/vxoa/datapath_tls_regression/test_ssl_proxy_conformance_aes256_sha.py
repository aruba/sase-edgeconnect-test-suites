import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_aes256_sha
]
class TestSSLProxyConformance034(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45283: Verification of SSL session establishment with Cipher "AES256-SHA"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['AES256-SHA'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_aes256_sha(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
