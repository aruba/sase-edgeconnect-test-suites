import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_radius_tacacs_report_edit_monuser
]
class TestRadiusTacacsReportEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in "RADIUS and TACACS" Report
    author: zzhou
    """
    def init(self):
        self.report = AuthTab(False)
    
    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_radius_tacacs'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).click(1)
        
    def test_RadiusTacacsReportEditMonuser(self):
        self.reportEditMonUserTemp()
