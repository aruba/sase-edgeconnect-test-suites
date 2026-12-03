import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_select
]
class TestAppGroupsTabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Application Groups report is correct when selecting different appliances.
    author: xjiang 
    """
    def init(self):
        self.report = AppGroupsTab()
    
    def test_appGroupsTabSelect(self):
        self.reportSelAppliancesTemp()
