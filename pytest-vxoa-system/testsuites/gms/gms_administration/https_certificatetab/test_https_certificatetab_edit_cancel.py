import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_httpscertificatetab_edit_cancel
]
class TestHTTPSCertificateTabEditCancel(GmsEditCancelTemp, unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in HTTPS Certificates tab works well.
    author: yizhang
    """

    def init(self):
        self.report = HTTPSCertificateTab()
        self.report.vel = self.report.be.el['vxoa_admin_https_certificate']

    def extra(self):
        self.custom_ca = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_custom'])

    def config(self):
        self.custom_ca.set(True)

    def getSettings(self):
        return self.custom_ca.value

    def test_HTTPSCertificateTabEditCancel(self):
        self.gmsEditCancelTemp()
