import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.https_certificate,
    pytest.mark.test_https_certificate_upload_rsa_2048_rsa_sha256
]
class TestHttpsCertificateRsa2048RsaSha256(GmsHTTPSCertificateUploadTemp,unittest.TestCase):
    """
    sel-1345:Verify certificates with Public Key rsa, Bits 2048, Signature rsa, Hash sha256 can be uploaded
    author: yizhang
    """
    def init(self):
        self.intercert = self.intercerts[2]
        self.certfile = self.certfiles[0]
        self.keyfile = random.choice(self.keyfiles[6:8])
    
    def test_HttpsCertificateRsa2048RsaSha256(self):
        self.gmsHTTPSCertificateUploadTemp()
