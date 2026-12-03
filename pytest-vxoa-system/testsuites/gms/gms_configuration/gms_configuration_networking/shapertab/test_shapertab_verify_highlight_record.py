import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.shapertab,
    pytest.mark.test_ShapertabVerifyHighlight
]
class TestShapertabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--Shaper.
    author: bdong
    """
    def init(self):
        self.report = ShaperTab()
        self.key_header = [self.report.el['table priority']]

    def test_ShapertabVerifyHighlight(self):
        self.reportEditHighlightTemp()
