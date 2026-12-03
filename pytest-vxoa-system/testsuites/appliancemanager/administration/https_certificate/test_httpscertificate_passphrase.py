import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_passphrase,
    pytest.mark.skip()
]
class TestHTTPSCertificatePassphrase(VxoaUploadHTTPSCertificateTemp, unittest.TestCase):
    """
    sel-1410:Verify the function of "passphrase" works well
    author: yizhang
    """
    def init(self):
        self.certs = self.drive_data['certs_encryped']
        self.passphrase = self.drive_data['passphrase'][0]
        
    def test_HTTPSCertificatePassphrase(self):
        self.vxoaUploadHTTPSCertificateTemp()
