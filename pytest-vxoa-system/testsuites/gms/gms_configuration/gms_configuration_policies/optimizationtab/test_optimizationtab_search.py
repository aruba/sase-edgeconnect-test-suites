import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_search
]
class TestOptimizationTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: rwei
    """
    def init(self):
        self.report = OptimizationTab()
    
    def test_OptimizationTabSearch(self):
        self.reportSearchTemp()
