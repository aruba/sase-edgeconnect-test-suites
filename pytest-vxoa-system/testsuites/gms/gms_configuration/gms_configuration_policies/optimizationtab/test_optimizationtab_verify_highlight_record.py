import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_OptimizationTabVerifyHighlight
]
class TestOptimizationTabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--Optimization policy.
    author: bdong
    """
    def init(self):
        self.report = OptimizationTab()
        self.key_header = [self.report.el['table priority']]

    def test_OptimizationTabVerifyHighlight(self):
        self.reportEditHighlightTemp()
