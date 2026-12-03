import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_default_view,
    pytest.mark.sanity_test
]
class TestOptimizationTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Optimization Policy tab.
    author: rwei
    """
    def init(self):
        self.report = OptimizationTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_OptimizationTabDefaultView(self):
        self.reportDefaultViewTemp()
