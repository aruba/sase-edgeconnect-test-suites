import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_export
]
class TestSslforsaasTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: zzhou
    """
    def init(self):
        self.report = SslforsaasTab()
        self.file_name = 'SSLSubstituteReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table edit'],self.report.el['table cert']], False)
        
    def config(self):
        self.els = self.tg.be.el["gms_templates_sslforsaas"]
        self.path = self.drive_data['path'][0]
        self.certs = random.choice(self.drive_data['cert_files'])
        temps = self.temps = self.tg.be.el['gms_templates']["link tn_sslforsaas"]

        self.step.genStep("choose custom ca certificate and choose decrypt-use ca certificate")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').set()
        self.tg.be.button(ui_name=self.els["button approve"], ignore_hidden=True,section=self.els['section ssl_decypt']).click(3)
        
        self.tg.be.radiobutton(ui_name=self.els["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').set(True)
        
        self.step.genStep('upload a PEM and key in template group')
        self.tg.be.button(ui_name=self.els["button add_cert"], ignore_hidden=True).click(1)
        self.tg.be.uploadfile(ui_name=self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + self.certs + '.pem')
        self.tg.be.uploadfile(ui_name=self.els['uploadfile key'], section=self.els['section add_cert']).set(self.path + self.certs + '.key')
        if 'none' not in self.certs:
            self.tg.be.inputbox(ui_name=self.els['inputbox passphrase'], section=self.els['section add_cert']).set(self.drive_data['passphrase'][0])
        self.tg.be.button(ui_name=self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
    def test_SslforsaasTabExport(self):
        self.reportExportTemp(config_req=True)
