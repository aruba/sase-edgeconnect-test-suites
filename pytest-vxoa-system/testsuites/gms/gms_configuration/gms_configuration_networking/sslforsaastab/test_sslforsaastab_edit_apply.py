import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_edit_apply
]
class TestSslforsaasTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "apply" of Edit dialog in Ssl for saas tab works well.
    author: llei
    """
    def init(self):
        self.report = SslforsaasTab()
        self.report.vel = self.report.be.el['vxoa_conf_saasopt']
        self.path = self.drive_data['path'][0]
        self.name = self.drive_data['cert_files'][0]
        self.passphrase = self.drive_data['passphrase'][0]


    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table cert']]

        sec = self.report.be.icon(attr=self.report.vel['icon dytable']).xpath
        self.decrypt = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_decrypt'], section=sec)
        self.custom_ca = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_custom_ca'], section=sec)
        self.upload = self.report.be.button(ui_name=self.report.vel['button def_upload_replace'], section=sec)

        self.decrypt.set(True)
        self.report.be.button(ui_name=self.report.vel['button approve']).click(1)
        self.custom_ca.set(True)
        self.upload.click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_ssl_cert']).set(self.path + self.name + '.pem')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_ssl_cert']).set(self.path + self.name + '.key')
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_ssl_cert']).set(self.passphrase)
        self.report.be.button(ui_name=self.report.vel['button add_cert'], section=self.report.vel['section add_ssl_cert']).click(3)
        self.conf_settings = [self.app_name, 'Yes', 'ca_1024_md5', 'ca_1024_md5', 'Mar 2 06:28:10 2025 GMT']

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_dont_decrypt'], section=self.report.be.icon(attr=self.report.vel['icon dytable']).xpath, axes='preceding-sibling').set(True)
        self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_builtin_ca'], section=self.report.be.icon(attr=self.report.vel['icon dytable']).xpath, axes='preceding-sibling').set(True)
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    
    def test_SslforsaasTabEditApply(self):
        self.gmsEditApplyTemp()
