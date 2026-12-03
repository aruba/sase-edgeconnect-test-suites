import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_default_view,
    pytest.mark.sanity_test
]
class TestAppGroupsTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Application Groups tab.
    author: xjiang 
    """
    def init(self):
        self.report = AppGroupsTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_appGroupsTabDefaultView(self):
        self.reportDefaultViewTemp()
