import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_httpscertificatetab_edit_default_view
]
class TestHTTPSCertificateTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "HTTPS Certificates"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = HTTPSCertificateTab()
        self.report.vel = self.report.be.el['vxoa_admin_https_certificate']
        self.exp_btn_status = {self.report.vel['button def_upload']:False}
        
    def test_HTTPSCertificateTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
