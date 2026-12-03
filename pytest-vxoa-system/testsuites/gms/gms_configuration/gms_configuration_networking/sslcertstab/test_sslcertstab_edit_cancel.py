import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_edit_cancel
]
class TestSslCertsTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in SSL Certificates tab works well.
    author: yizhang
    """
    def init(self):
        self.report = SslCertsTab()
        self.report.vel = self.report.be.el['vxoa_conf_sslcerts']
        self.path = self.drive_data['path'][0]
        self.name = self.drive_data['cert_files'][0]
        self.passphrase = self.drive_data['passphrase'][0]
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(self.path + self.name + '.pem')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_cert']).set(self.path + self.name + '.key')
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_cert']).set(self.passphrase)
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(3)
        
    def getSettings(self):
        settings = []
        self.report.vtb = self.report.tb(table=self.edit_section)
        settings.append(sorted(self.report.vtb.data()))
        return settings
    
    def test_SslCertsTabEditCancel(self):
        self.gmsEditCancelTemp()
