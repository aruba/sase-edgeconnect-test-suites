import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_edit_monuser
]
class TestAuthenticationReportEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Authentication Report tab
    author: zzhou
    """
    def init(self):
        self.report = AuthTab()
        
    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_authentication']).click(1)

    def test_AuthenticationReportEditMonuser(self):
        self.reportEditMonUserTemp()
