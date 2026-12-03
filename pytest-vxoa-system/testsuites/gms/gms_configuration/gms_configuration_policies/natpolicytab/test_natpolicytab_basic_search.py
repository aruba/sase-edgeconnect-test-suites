import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_search
]
class TestNatPolicyTabBasicSearch(ReportSearchTemp,unittest.TestCase):
    """
    sel-1299:Verify the button 'Search' can work well on Basic page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(True)

    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_basic']).click()
    
    def test_natPolicyTabBasicSearch(self):
        self.reportSearchTemp()
