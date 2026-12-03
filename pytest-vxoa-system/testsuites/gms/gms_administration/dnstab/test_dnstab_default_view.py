import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_default_view,
    pytest.mark.sanity_test
]
class TestDnsTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of DNS Report
    author: wchen
    """
    def init(self):
        self.report = DnsTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_dnstabDefaultView(self):
        self.reportDefaultViewTemp()
