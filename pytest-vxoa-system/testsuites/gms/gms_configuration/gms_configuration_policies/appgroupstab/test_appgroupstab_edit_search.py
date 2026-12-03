import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_edit_search
]
class TestAppGroupsTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly for application groups after click edit
    author: zzhou
    """
    def init(self):
        self.report = AppGroupsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_group']
        self.search_column = self.report.vel['table hdr_grp_name']
        
    def test_appGroupsTabEditSearch(self):
        self.reportEditSearchTemp()
