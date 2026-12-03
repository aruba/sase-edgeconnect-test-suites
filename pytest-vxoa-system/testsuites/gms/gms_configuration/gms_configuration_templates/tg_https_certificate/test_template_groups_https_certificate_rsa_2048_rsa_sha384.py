import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_https_certificate,
    pytest.mark.test_template_groups_https_certificate_rsa_2048_rsa_sha384
]
class TestTemplateGroupsHttpscertificateRsa2048RsaSha384(TgHTTPSCertificateUploadTemp, unittest.TestCase):
    """
    GMS-10332: Verify HTTPS Certificate with public key rsa, bits 2048, signature rsa, hash sha384 can be applied to appliance
    author: yizhang
    """
    def init(self):
        self.certs = ['ca_rsa', 'server_rsa_2048_rsa_sha384', random.choice(['server_rsa_2048_pkcs1','server_rsa_2048_pkcs8'])]
        
    def test_TemplateGroupsHttpscertificateRsa2048RsaSha384(self):
        self.tgHTTPSCertificateUploadTemp()
