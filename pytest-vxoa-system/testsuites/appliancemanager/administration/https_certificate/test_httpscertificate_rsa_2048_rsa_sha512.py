import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_rsa_2048_rsa_sha512
]
class TestHTTPSCertificateRsa2048RsaSha512(VxoaUploadHTTPSCertificateTemp, unittest.TestCase):
    """
    sel-1405:Verify certificates with Public Key rsa, Bits 2048, Signature rsa, Hash sha512 can be uploaded
    author: yizhang
    """
    def init(self):
        self.certs = ['ca_rsa', 'server_rsa_2048_rsa_sha512', random.choice(['server_rsa_2048_pkcs1', 'server_rsa_2048_pkcs8'])]
        
    def test_HTTPSCertificateRsa2048RsaSha512(self):
        self.vxoaUploadHTTPSCertificateTemp()
