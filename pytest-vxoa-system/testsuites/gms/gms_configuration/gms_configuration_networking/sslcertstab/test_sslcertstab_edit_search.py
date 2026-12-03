import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_edit_search
]
class TestSslCertsTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "search "field can filter correctly after click edit
    author: zzhou
    """
    def init(self):
        self.report = SslCertsTab()
        self.search_column= self.report.el['table issuer']
        self.report.vel=self.report.be.el['vxoa_conf_sslcerts']

    def config(self):
        path = self.drive_data['path'][0]
        cert = random.choice([x for x in self.drive_data['cert_files'] if 'none' in x])
        passphrase = self.drive_data['passphrase'][0]
        self.step.genStep("click add button then add related infor")
        self.report.be.button(ui_name=self.report.vel['button def_add'],section=self.edit_section).click(1)
        self.report.be.checkbox(ui_name=self.report.vel['checkbox pfx'], section=self.report.vel['section add_cert']).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path + cert + '.pfx')
        time.sleep(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox password'], section=self.report.vel['section add_cert']).set(passphrase)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_cert']).set(passphrase)
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(2)
        self.report.waitWaitingDialogInvisiable()
        
    def restore(self):
        self.report.vtb.delete()
    
    def test_SslCertsTabEditSearch(self):
        self.reportEditSearchTemp()
