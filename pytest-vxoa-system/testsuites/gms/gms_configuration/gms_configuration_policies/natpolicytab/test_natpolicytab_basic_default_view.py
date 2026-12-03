import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_default_view,
    pytest.mark.sanity_test
]
class TestNatpolicyTabBasicDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    sel-1132:Verify the default view of Nat policies on Basic page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(True)
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
       
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        self.report.be.button(ui_name=self.report.el['button def_basic']).click()
         
    def test_NatpolicyTabBasicDefaultView(self):
        self.reportDefaultViewTemp()
