import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_rsa_2048_rsa_sha224
]
class TestHTTPSCertificateRsa2048RsaSha224(VxoaUploadHTTPSCertificateTemp, unittest.TestCase):
    """
    sel-1402:Verify certificates with Public Key rsa, Bits 2048, Signature rsa, Hash sha224 can be uploaded
    author: yizhang
    """
    def init(self):
        self.certs = ['ca_rsa', 'server_rsa_2048_rsa_sha224', random.choice(['server_rsa_2048_pkcs1', 'server_rsa_2048_pkcs8'])]
        
    def test_HTTPSCertificateRsa2048RsaSha224(self):
        self.vxoaUploadHTTPSCertificateTemp()
