import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_export
]
class TestSslCertsTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: rwei
    """
    def init(self):
        self.report = SslCertsTab()
        self.file_name = 'SSLReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table edit'],self.report.el['table cert'],self.report.el['table exp_date'],self.report.el['table issued_to']], False)
    
    def config(self):
        els = self.tg.be.el["gms_templates_sslcerts"]
        path = self.drive_data['path'][0]
        cert = random.choice(self.drive_data['cert_files'])
        passphrase = self.drive_data['passphrase'][0]
        self.tg.be.radiobutton(ui_name=els["radiobutton replace"], ignore_hidden=True, axes='preceding-sibling').set(True)
        self.tg.be.button(ui_name=els["button addcert"], ignore_hidden=True).click()
        self.tg.be.uploadfile(ui_name=els['uploadfile cert'], section=els['section add_cert']).set(path + cert + '.pem')
        self.tg.be.uploadfile(ui_name=els['uploadfile key'], section=els['section add_cert']).set(path + cert + '.key')
        if 'none' not in cert:
            self.tg.be.inputbox(ui_name=els['inputbox passphrase'], section=els['section add_cert']).set(passphrase)
        self.tg.be.inputbox(ui_name=els['inputbox comment'], section=els['section add_cert']).set(cert)
        self.tg.be.button(ui_name=els['button dialog_add'], section=els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
    
    def restore(self):
        self.tg.tb.delete()
    
    def test_SslCertsTabExport(self):
        self.reportExportTemp(config_req=True)
