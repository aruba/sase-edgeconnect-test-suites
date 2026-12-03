import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_ecdhe_rsa_aes128_gcm_sha256
]
class TestSSLProxyConformance037(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45286: Verification of SSL session establishment with Cipher "ECDHE-RSA-AES128-GCM-SHA256"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['ECDHE-RSA-AES128-GCM-SHA256'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_ecdhe_rsa_aes128_gcm_sha256(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
