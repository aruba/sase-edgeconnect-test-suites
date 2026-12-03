import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_default_view,
    pytest.mark.sanity_test
]
class TestAuthenticationReportDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Authentication Report
    author: wchen
    """
    def init(self):
        self.report = AuthTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
    
    def before(self):
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_authentication'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_authentication']).loc.get_attribute('class'))
        
    def test_AuthenticationReportDefaultView(self):
        self.reportDefaultViewTemp()
