import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_expiration
]
class TestHTTPSCertificateExpiration(VxoaUploadHTTPSCertificateTemp, unittest.TestCase):
    """
    sel-1416:Verify "Expiration" is highlighted in red when uploading expired certificates
    author: yizhang
    """
    def init(self):
        self.certs = self.drive_data['certs_expired']
    
    def verify(self):
        self.step.genStep("Verify text in 'Expiration' is highlighted in red.")
        expiration_style = self.page.be.icon(attr=self.page.el['icon expiration'],num=2).loc.get_attribute("style")
        assert_true('red' in expiration_style,expiration_style)
    
    def test_HTTPSCertificateExpiration(self):
        self.vxoaUploadHTTPSCertificateTemp()
