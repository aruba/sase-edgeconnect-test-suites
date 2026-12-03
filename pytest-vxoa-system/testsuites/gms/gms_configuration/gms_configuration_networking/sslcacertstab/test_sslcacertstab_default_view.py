import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstab_default_view,
    pytest.mark.sanity_test
]
class TestSslCaCertsTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Ssl CA Certs Tab
    author: zzhou
    """
    def init(self):
        self.report = SslCaCertsTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_SslCaCertsTabDefaultView(self):
        self.reportDefaultViewTemp()

