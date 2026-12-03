import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstab_edit_apply
]
class TestSslCaCertsTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in SSL CA Certificates tab works well.
    author: llei
    """
    def init(self):
        self.report = SslCaCertsTab()
        self.report.vel = self.report.be.el['vxoa_conf_sslcacerts']
        self.path = self.drive_data['path'][0]
        self.name = self.drive_data['cert_files'][0]
    
    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table cert']]

        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.edit_section).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(self.path + self.name + '.pem')
        time.sleep(2)
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(2)
        self.report.waitWaitingDialogInvisiable()

        self.conf_settings = [self.app_name, 'ca_1024_md5', 'ca_1024_md5', 'Mar 2 06:28:10 2025 GMT']

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(30)
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_SslCaCertsTabEditApply(self):
        self.gmsEditApplyTemp()
