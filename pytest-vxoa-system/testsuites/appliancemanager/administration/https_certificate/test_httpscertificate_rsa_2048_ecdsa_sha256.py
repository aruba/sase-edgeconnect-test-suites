import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_rsa_2048_ecdsa_sha256
]
class TestHTTPSCertificateRsa2048EcdsaSha256(VxoaUploadHTTPSCertificateTemp, unittest.TestCase):
    """
    sel-1407:Verify certificates with Public Key rsa, Bits 2048, Signature ecdsa, Hash sha256 can be uploaded
    author: yizhang
    """
    def init(self):
        self.certs = ['ca_ecdsa', 'server_rsa_2048_ecdsa_sha256', random.choice(['server_rsa_2048_pkcs1', 'server_rsa_2048_pkcs8'])]
        
    def test_HTTPSCertificateRsa2048EcdsaSha256(self):
        self.vxoaUploadHTTPSCertificateTemp()
