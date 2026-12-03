import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_search
]
class TestNatPolicyTabAdvancedSearch(ReportSearchTemp,unittest.TestCase):
    """
    sel-1302:Verify the button 'Search' can work well on Advanced page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(False)

    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_advanced']).click()
    
    def test_natPolicyTabAdvancedSearch(self):
        self.reportSearchTemp()
