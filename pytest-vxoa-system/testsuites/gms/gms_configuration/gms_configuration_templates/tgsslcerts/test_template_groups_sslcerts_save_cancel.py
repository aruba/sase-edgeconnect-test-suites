import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcerts,
    pytest.mark.test_template_groups_sslcerts_save_cancel
]
class TestTemplateGroupsSSLCertSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS SSL Cert Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_sslcerts']
        self.tgel = self.tg.be.el['gms_templates_sslcerts']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.path = self.drive_data['path'][0]
        self.certs = random.choice(self.drive_data['cert_files'])
        
    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.tg.be.button(ui_name=self.tgel["button addcert"], ignore_hidden=True).click(1)
        self.tg.be.uploadfile(ui_name=self.tgel['uploadfile cert'], section=self.tgel['section add_cert']).set(self.path + self.certs + '.pem')
        self.tg.be.uploadfile(ui_name=self.tgel['uploadfile key'], section=self.tgel['section add_cert']).set(self.path + self.certs + '.key')
        if 'none' not in self.certs:
            self.tg.be.inputbox(ui_name=self.tgel['inputbox passphrase'], section=self.tgel['section add_cert']).set(self.drive_data['passphrase'][0])
        self.tg.be.button(ui_name=self.tgel['button dialog_add'], section=self.tgel['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        self.config_def_data = self.tg.tb.data()
    
    def configUsr(self):
        self.tg.tb.delete()
        self.config_usr_data = self.tg.tb.data()
        
    def verifyCancel(self):
        curr_data = self.tg.tb.data()
        assert_true(assertRecordsEqual(curr_data, self.orig_data))
        
    def verifySaveAs(self):
        curr_data = self.tg.tb.data()
        assert_true(assertRecordsEqual(curr_data, self.config_def_data))
    
    def verifySave(self):
        curr_data = self.tg.tb.data()
        assert_true(assertRecordsEqual(curr_data, self.config_usr_data))
        
    def test_TemplateGroupsSSLCertSaveCancel(self):
        self.tgSaveCancelTemp()
