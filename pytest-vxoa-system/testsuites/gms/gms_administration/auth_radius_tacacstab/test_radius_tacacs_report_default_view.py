import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_radius_tacacs_report_default_view
]
class TestRadiusTacacsReportDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "RADIUS and TACACS" Report
    author: yizhang
    """
    def init(self):
        self.report = AuthTab(False)
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
    
    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_radius_tacacs'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).click(1)
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_radius_tacacs'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).loc.get_attribute('class'))
        
    def test_RadiusTacacsReportDefaultView(self):
        self.reportDefaultViewTemp()
