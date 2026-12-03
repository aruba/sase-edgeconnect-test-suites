import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_select
]
class TestOptimizationTabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify the table in Optimization Policy tab when selecting different appliances.
    author: rwei
    """
    def init(self):
        self.report = OptimizationTab()
        
    def test_OptimizationTabSelect(self):
        self.reportSelAppliancesTemp()
