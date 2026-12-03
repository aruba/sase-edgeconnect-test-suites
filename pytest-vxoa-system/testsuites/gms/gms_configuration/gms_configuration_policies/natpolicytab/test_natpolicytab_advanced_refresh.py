import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_refresh
]
class TestNatPolicyTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    sel-1304:Verify the button 'Refer' can work well on Advanced page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(False)
    
    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_advanced']).click()
        self.exp_msg = self.report.el['text fail_to_get_data'] % self.app2['name'].upper()
    
    def test_natPolicyTabAdvancedRefresh(self):
        self.reportRefreshTemp(config_req=False)
