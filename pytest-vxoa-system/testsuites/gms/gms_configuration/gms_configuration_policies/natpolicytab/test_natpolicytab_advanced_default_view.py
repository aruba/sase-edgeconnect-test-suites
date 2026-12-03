import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_default_view,
    pytest.mark.sanity_test
]
class TestNatpolicyTabAdvancedDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    sel-1132:Verify the default view of Nat policies-advanced page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(False)
        self.exp_btn_status = {self.report.el['button def_export']:True}
       
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        self.report.be.button(ui_name=self.report.el['button def_advanced']).click()

    def test_NatpolicyTabAdvancedDefaultView(self):
        self.reportDefaultViewTemp()
