import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_default_view,
    pytest.mark.sanity_test
]
class TestUDAtabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of UDA tab.
    author: rwei
    """
    def init(self):
        self.report = UDATab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
    
    def test_UDAtabDefaultView(self):
        self.reportDefaultViewTemp()
