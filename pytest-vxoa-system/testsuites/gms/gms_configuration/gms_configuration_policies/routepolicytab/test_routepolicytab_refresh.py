import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_refresh
]
class TestRoutePolicyTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify the function of button 'Refresh' in Route Policy tab.
    author: rwei
    """
    def init(self):
        self.report = RoutePolicyTab()
    
    def config(self):
        self.el = self.tg.be.el['gms_templates_route_policies']
        self.tg.be.button(ui_name=self.el['button add_rule'], ignore_hidden=True).click()
        
    def test_RoutePolicyTabRefresh(self):
        self.reportRefreshTemp()
