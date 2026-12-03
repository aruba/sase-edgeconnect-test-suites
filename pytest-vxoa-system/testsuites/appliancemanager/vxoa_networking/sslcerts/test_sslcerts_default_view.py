import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcerts,
    pytest.mark.test_sslcerts_default_view
]
class TestSslCertsDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of SSL Certificates
    author: rwei
    """
    def init(self):
        self.page = SslCerts()
        self.exp_btn_status = {self.page.el['button def_add']:True, self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        
    def test_SslCertsDefaultView(self):
        self.vxoaDefaultViewTemp()
