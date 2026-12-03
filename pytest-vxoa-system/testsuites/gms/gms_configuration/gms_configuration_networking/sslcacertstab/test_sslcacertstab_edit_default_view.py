import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstab_edit_default_view
]
class TestSslCaCertsTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "SSL CA Certificates"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = SslCaCertsTab()
        self.report.vel = self.report.be.el['vxoa_conf_sslcacerts']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
        
    def test_SslCaCertsTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
