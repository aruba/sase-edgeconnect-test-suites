import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.test_TCAtabVerifyHighlight
]
class TestTCAtabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--TCA tab.
    author: bdong
    """
    def init(self):
        self.report = TCATab()
        self.key_header = [self.report.el['table name']]

    def test_TCAtabVerifyHighlight(self):
        self.reportEditHighlightTemp()
