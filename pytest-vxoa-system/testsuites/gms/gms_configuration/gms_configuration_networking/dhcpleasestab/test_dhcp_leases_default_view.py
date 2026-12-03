import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.dhcpleasestab,
    pytest.mark.test_dhcpleasestab_default_view,
    pytest.mark.sanity_test
]
class TestDhcpleasesTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of dhcp leases tab.
    author: zzhou
    """
    def init(self):
        self.report = DhcpLeasesTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
         
    def test_DhcpleasesTabDefaultView(self):
        self.reportDefaultViewTemp()
