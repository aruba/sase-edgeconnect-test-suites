import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_dhe_rsa_aes256_sha256
]
class TestSSLProxyConformance014(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45263: Verification of SSL session establishment with Cipher "DHE-RSA-AES256-SHA256"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['DHE-RSA-AES256-SHA256'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_dhe_rsa_aes256_sha256(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
