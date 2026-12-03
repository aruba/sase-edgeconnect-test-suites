import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.https_certificate,
    pytest.mark.test_https_certificate_upload_rsa_2048_ecdsa_sha256
]
class TestHttpsCertificateRsa2048EcdsaSha256(GmsHTTPSCertificateUploadTemp,unittest.TestCase):
    """
    sel-1348:Verify certificates with Public Key rsa, Bits 2048, Signature ecdsa, Hash sha256 can be uploaded
    author: yizhang
    """
    def init(self):
        self.intercert = self.intercerts[1]
        self.certfile = self.certfiles[3]
        self.keyfile = random.choice(self.keyfiles[6:8])
    
    def test_HttpsCertificateRsa2048EcdsaSha256(self):
        self.gmsHTTPSCertificateUploadTemp()
