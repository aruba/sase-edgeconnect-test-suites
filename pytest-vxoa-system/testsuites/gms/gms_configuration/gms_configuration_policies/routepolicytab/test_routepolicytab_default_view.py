import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_default_view,
    pytest.mark.sanity_test
]
class TestRoutePolicyTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Route Policy tab.
    author: rwei
    """
    def init(self):
        self.report = RoutePolicyTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_routePolicyTabDefaultView(self):
        self.reportDefaultViewTemp()
