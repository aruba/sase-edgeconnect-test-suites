import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_https_certificate,
    pytest.mark.test_template_groups_https_certificate_expiration
]
class TestTemplateGroupsHttpscertificateExpiration(TgHTTPSCertificateUploadTemp, unittest.TestCase):
    """
    GMS-10399: Verify "Expiration" is highlighted in red when uploading expired certificates
    author: yizhang
    """
    def init(self):
        self.certs = ['ca_rsa_expired', 'server_rsa_2048_rsa_sha256_expired', 'server_rsa_2048_pkcs1_expired']
    
    def verify(self):
        self.step.genStep("Verify text in 'Expiration' is highlighted in red.")
        expiration_style = self.tg.be.icon(attr=self.el['icon expiration'],num=2).loc.get_attribute("style")
        assert_true('red' in expiration_style,expiration_style)
    
    def test_TemplateGroupsHttpscertificateExpiration(self):
        self.tgHTTPSCertificateUploadTemp()
