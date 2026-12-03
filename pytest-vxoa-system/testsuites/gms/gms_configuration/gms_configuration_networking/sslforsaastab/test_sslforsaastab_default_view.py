import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_default_view,
    pytest.mark.sanity_test
]
class TestSslforsaasTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Ssl for saas Tab
    author: zzhou
    """
    def init(self):
        self.report = SslforsaasTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
        
    def test_SslforsaasTabDefaultView(self):
        self.reportDefaultViewTemp()
