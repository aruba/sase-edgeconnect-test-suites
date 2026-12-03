import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_UserstabVerifyHighlight
]
class TestUserstabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--Users Tab.
    author: bdong
    """
    def init(self):
        self.report = UsersTab()
        self.key_header = [self.report.el['table user_name']]

    def test_UserstabVerifyHighlight(self):
        self.reportEditHighlightTemp()
