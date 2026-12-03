import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_default_view,
    pytest.mark.sanity_test
]
class TestACLSTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Access Lists" tab is correct.
    author: yizhang
    """
    def init(self):
        self.report = ACLSTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_ACLSTabDefaultView(self):
        self.reportDefaultViewTemp()
