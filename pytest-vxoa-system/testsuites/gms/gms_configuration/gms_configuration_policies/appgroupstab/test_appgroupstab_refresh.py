import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_refresh
]
class TestAppGroupsTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: xjiang 
    """
    def init(self):
        self.report = AppGroupsTab()

    def test_appGroupsTabRefresh(self):
        self.reportRefreshTemp()
