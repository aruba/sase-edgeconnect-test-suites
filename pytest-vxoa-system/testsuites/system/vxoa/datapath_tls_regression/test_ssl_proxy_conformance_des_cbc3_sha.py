import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_des_cbc3_sha
]
class TestSSLProxyConformance097(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45346: Verification of SSL session establishment with Cipher "DES-CBC3-SHA"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['DES-CBC3-SHA'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_des_cbc3_sha(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
