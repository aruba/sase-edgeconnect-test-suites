import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_default_view,
    pytest.mark.sanity_test
]
class TestShaperTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Shaper Report
    author: wchen
    """
    def init(self):
        self.report = ShaperTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_shaperTabDefaultView(self):
        self.reportDefaultViewTemp()
