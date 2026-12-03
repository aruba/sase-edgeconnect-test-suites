import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_default_view,
    pytest.mark.sanity_test
]

class TestSaasoptimizationTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Saas-optimization tab.
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_SaasoptimizationTabDefaultView(self):
        self.reportDefaultViewTemp()
