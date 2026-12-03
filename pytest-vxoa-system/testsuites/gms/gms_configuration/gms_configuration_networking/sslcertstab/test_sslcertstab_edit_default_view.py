import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_edit_default_view
]
class TestSslCertsTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "SSL Certificates"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = SslCertsTab()
        self.report.vel = self.report.be.el['vxoa_conf_sslcerts']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
        
    def test_SslCertsTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
