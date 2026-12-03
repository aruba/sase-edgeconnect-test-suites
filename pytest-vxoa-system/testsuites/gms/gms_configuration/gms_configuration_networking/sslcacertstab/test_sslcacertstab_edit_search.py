import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstab_edit_search
]
class TestSslcaCertsTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly after click edit
    author: zzhou
    """
    def init(self):
        self.report = SslCaCertsTab()
        self.search_column= self.report.el['table issuer']
        self.report.vel=self.report.be.el['vxoa_conf_sslcacerts']

    def config(self):
        path = self.drive_data['path'][0]
        name = self.drive_data['cert_files'][1]
        self.step.genStep('Add pfx certificate file %s' % name)
        self.report.be.button(ui_name=self.report.vel['button def_add'],section=self.edit_section).click(1)
        self.report.be.checkbox(ui_name=self.report.vel['checkbox sub_box'], section=self.report.vel['section add_cert']).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path + name + '.pfx')
        time.sleep(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox password'], section=self.report.vel['section add_cert']).set(self.drive_data['password'])
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(2)
        self.report.waitWaitingDialogInvisiable()
            
    def after(self):
        self.report.vtb.delete()
        
    def test_sslcacerttabEditSearch(self):
        self.reportEditSearchTemp()

