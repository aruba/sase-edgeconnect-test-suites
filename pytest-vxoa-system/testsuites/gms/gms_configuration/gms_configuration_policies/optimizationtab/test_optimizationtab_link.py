import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_link
]
class TestOptimizationTabLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify navigate to templates tab when clicking on link in Optimization Policy tab.
    author: rwei
    """
    def init(self):
        self.report = OptimizationTab()
        self.temp = self.tg.el['link tn_opt_policies']
        
    def test_OptimizationTabLink(self):
        self.reportTemplateLinkTemp()
