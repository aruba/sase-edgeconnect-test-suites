import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_default_view,
    pytest.mark.sanity_test
]
class TestNetFlowTabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of "NetFlow" tab is correct.
    author: rwei
    """
    def init(self):
        self.report = NetFlowTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_NetFlowTabDefaultView(self):
        self.reportDefaultViewTemp()
