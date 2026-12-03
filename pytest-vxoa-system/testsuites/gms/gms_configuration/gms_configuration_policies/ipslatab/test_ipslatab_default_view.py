import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.TestIpslatabDefaultView,
    pytest.mark.sanity_test
]
class TestIpslatabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    GMS-10598: Verify default view of tab "IP SLA".
    author: yizhang
    """
    def init(self):
        self.report = IpslaTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
        self.help_link = True
    
    def test_IpslatabDefaultView(self):
        self.reportDefaultViewTemp()
