import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_AppgroupstabVerifyHighlight
]
class TestAppgroupstabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--App Groups.
    author: bdong
    """
    def init(self):
        self.report = AppGroupsTab()
        self.key_header = [self.report.el['table group_name']]

    def test_AppgroupstabVerifyHighlight(self):
        self.reportEditHighlightTemp()
