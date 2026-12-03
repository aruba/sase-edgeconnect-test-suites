import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_search
]
class TestAppGroupsTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly for application groups.
    author: xjiang 
    """
    def init(self):
        self.report = AppGroupsTab()
        
    def test_appGroupsTabSearch(self):
        self.reportSearchTemp()
