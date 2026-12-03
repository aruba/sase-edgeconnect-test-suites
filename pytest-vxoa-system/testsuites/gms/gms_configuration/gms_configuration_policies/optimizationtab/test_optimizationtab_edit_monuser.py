import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_edit_monuser
]
class TestOptimizationTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Optimization Policy tab.
    author: zzhou
    """
    def init(self):
        self.report = OptimizationTab()
        
    def test_OptimizationTabEditMonuser(self):
        self.reportEditMonUserTemp()
