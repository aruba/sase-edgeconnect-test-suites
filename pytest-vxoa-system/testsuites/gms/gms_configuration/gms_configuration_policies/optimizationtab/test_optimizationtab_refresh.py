import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_refresh
]
class TestOptimizationTabRefresh(ReportRefreshTemp, unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: rwei
    """
    def init(self):
        self.report = OptimizationTab()
    
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table edit'],self.report.el['table tcp_detail']], included=False)
    
    def test_OptimizationTabRefresh(self):
        self.reportRefreshTemp(False)
