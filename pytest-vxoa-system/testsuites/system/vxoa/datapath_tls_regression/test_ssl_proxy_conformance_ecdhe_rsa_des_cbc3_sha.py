import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_ecdhe_rsa_des_cbc3_sha
]
class TestSSLProxyConformance086(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45335: Verification of SSL session establishment with Cipher "ECDHE-RSA-DES-CBC3-SHA"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['ECDHE-RSA-DES-CBC3-SHA'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_ecdhe_rsa_des_cbc3_sha(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
