import pytest
import lab_credentials
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_https_certificate,
    pytest.mark.test_template_groups_https_certificate_passphrase,
    pytest.mark.skip()
]
class TestTemplateGroupsHttpscertificatePassphrase(TgHTTPSCertificateUploadTemp, unittest.TestCase):
    """
    GMS-10398: Verify the function of inputbox "passphrase" works well
    author: yizhang
    """
    def init(self):
        self.certs = ['ca_rsa', 'server_rsa_2048_rsa_sha256', 'server_rsa_2048_pkcs1_encryped_aes128']
        self.passphrase = lab_credentials.get('ssl_key_passphrase')
        
    def test_TemplateGroupsHttpscertificatePassphrase(self):
        self.tgHTTPSCertificateUploadTemp()
