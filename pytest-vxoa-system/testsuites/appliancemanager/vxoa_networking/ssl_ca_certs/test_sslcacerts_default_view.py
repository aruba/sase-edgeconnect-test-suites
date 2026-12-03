import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_default_view
]
class TestSslcaCertsDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of SSL CA Certificates
    author: zzhou
    """
    def init(self):
        self.page = SslcaCerts()
        self.exp_btn_status = {self.page.el['button def_add']:True, self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.target_url = {self.page.el['link widget_opt']:self.drive_data['urls'][0]}
        
    def el_is_displayed(self):
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'],section=self.el_section).is_displayed()
        self.page.be.select(ui_name=self.page.el['select show'],section=self.el_section).is_displayed()
        
    def test_SslcaCertsDefaultView(self):
        self.vxoaDefaultViewTemp()
