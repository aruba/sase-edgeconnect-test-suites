import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.test_snmptab_default_view,
    pytest.mark.sanity_test
]
class TestSNMPTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "SNMP" tab is correct.
    author:yizhang
    """
    def init(self):
        self.report = SNMPTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_SNMPTabDefaultView(self):
        self.reportDefaultViewTemp()
