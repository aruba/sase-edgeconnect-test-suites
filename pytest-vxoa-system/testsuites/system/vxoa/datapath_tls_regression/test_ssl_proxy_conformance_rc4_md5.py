import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_conformance_rc4_md5
]
class TestSSLProxyConformance084(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45333: Verification of SSL session establishment with Cipher "RC4-MD5"
    author: ytan
    """
    def init(self):
        self.test_type = "Conformance"
        self.before()
        self.ciphers['RC4-MD5'] = "TTTTTTTT"

    def test_ssl_proxy_conformance_rc4_md5(self):
        self.systemVxoaSSLProxyTrafficTemp_Conformance()
