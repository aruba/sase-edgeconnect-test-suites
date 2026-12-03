import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_edit_cancel
]
class TestSslforsaasTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Ssl for saas tab works well.
    author: yizhang
    """
    def init(self):
        self.report = SslforsaasTab()
        self.report.vel = self.report.be.el['vxoa_conf_saasopt']
        self.path = self.drive_data['path'][0]
        self.name = self.drive_data['cert_files'][0]
        self.passphrase = self.drive_data['passphrase'][0]
    
    def extra(self):
        sec = self.report.be.icon(attr=self.report.vel['icon dytable']).xpath
        self.dont_decrypt = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_dont_decrypt'], section=sec)
        self.decrypt = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_decrypt'], section=sec)
        self.buitin_ca = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_builtin_ca'], section=sec)
        self.custom_ca = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_custom_ca'], section=sec)
        self.download = self.report.be.button(ui_name=self.report.vel['button builtin_ca_download'], section=sec)
        self.regenerate = self.report.be.button(ui_name=self.report.vel['button def_regenerate'], section=sec)
        self.upload = self.report.be.button(ui_name=self.report.vel['button def_upload_replace'], section=sec)
        self.delete = self.report.be.button(ui_name=self.report.vel['button def_delete'], section=sec)
        self.issuer = self.report.be.icon(attr=self.report.vel['icon issuer_label'], num=2, section=sec)
        self.issued_to = self.report.be.icon(attr=self.report.vel['icon issuer_label'], num=2, section=sec)
        self.expiration = self.report.be.icon(attr=self.report.vel['icon expiration_label'], num=2, section=sec)
        
    def config(self):
        self.decrypt.set(True)
        self.report.be.button(ui_name=self.report.vel['button approve']).click(1)
        self.custom_ca.set(True)
        self.upload.click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_ssl_cert']).set(self.path + self.name + '.pem')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_ssl_cert']).set(self.path + self.name + '.key')
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_ssl_cert']).set(self.passphrase)
        self.report.be.button(ui_name=self.report.vel['button add_cert'], section=self.report.vel['section add_ssl_cert']).click(3)
        
    def getSettings(self):
        settings = []
        settings.append(self.dont_decrypt.value)
        settings.append(self.decrypt.value)
        settings.append(self.buitin_ca.value)
        settings.append(self.custom_ca.value)
        settings.append(self.issuer.text)
        settings.append(self.issued_to.text)
        settings.append(self.expiration.text)
        settings.append(self.download.is_enabled())
        settings.append(self.regenerate.is_enabled())
        settings.append(self.upload.is_enabled())
        settings.append(self.delete.is_enabled())
        return settings
    
    def test_SslforsaasTabEditCancel(self):
        self.gmsEditCancelTemp()
