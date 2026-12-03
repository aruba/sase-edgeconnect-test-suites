import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_https_certificatetab_export
]
class TestHTTPSCertificateTabExport(ReportExportTemp,unittest.TestCase):
    """
    GMS-10345: Verify correct data will be exported when clicking "Export" button.
    author: yizhang 
    """
    def init(self):
        self.report = HTTPSCertificateTab()
        self.file_name = 'HTTPSCertReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table edit'], self.report.el['table certificate']], False)

    def config(self):
        el = self.tg.be.el['gms_templates_https_certificate']
        self.tg.uploadHTTPSCertificate(self.drive_data["certs"])
        self.tg.be.button(ui_name=el['button add_dlg_add']).click()
        self.tg.waitWaitingDialogInvisiable()
        
    def test_HTTPSCertificateTabExport(self):
        self.reportExportTemp(config_req=True)
