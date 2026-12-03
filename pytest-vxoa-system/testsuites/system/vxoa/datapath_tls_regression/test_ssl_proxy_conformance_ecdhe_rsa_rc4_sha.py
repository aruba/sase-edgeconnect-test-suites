import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_ecdhe_rsa_rc4_sha
]
class TestSSLProxyConformance079(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45328: Verification of SSL session establishment with Cipher "ECDHE-RSA-RC4-SHA"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['ECDHE-RSA-RC4-SHA'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_ecdhe_rsa_rc4_sha(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
