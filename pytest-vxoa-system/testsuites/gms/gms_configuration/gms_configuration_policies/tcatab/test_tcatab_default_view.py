import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.TestTCAtabDefaultView,
    pytest.mark.sanity_test
]
class TestTCAtabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of TCA tab.
    author: bdong
    """
    def init(self):
        self.report = TCATab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
    
    def test_TCAtabDefaultView(self):
        self.reportDefaultViewTemp()
