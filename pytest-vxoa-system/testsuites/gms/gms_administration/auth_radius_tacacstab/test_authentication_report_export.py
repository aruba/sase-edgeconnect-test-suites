import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_export
]
class TestAuthenticationReportExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: wchen
    """
    def init(self):
        self.report = AuthTab()
        self.file_name = 'authReport-%m-%d-%Y.csv'
        self.file_title = 'Authentication Report'
    
    def config(self):
        self.tg.be.select(ui_name=self.tg.be.el['gms_template_auth']['select auth_order_second'],ignore_hidden=True,axes='following-sibling').set('Local')
        self.tg.be.select(ui_name=self.tg.be.el['gms_template_auth']['select auth_order_third'],ignore_hidden=True,axes='following-sibling').set('Local')
        
    def test_authenticationReportExport(self):
        self.reportExportTemp(config_req=True)
