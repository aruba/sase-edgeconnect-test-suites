import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_https_certificate,
    pytest.mark.test_template_groups_https_certificate_save_cancel
]
class TestTemplateGroupsHttpscertificateSaveCancel(TGSaveCancelTemp, unittest.TestCase):
    """
    GMS-10326: Verify HTTPS Certificate settings can be saved and canceled
    author: yizhang
    """
    def init(self):
        self.temp = self.tg.el['link tn_https_certificate']
        self.tgel = self.tg.be.el['gms_templates_https_certificate']
        self.certs = self.drive_data['certs']
        self.certs2 = self.drive_data['certs2']
    
    def __getSettings(self):
        self.step.genStep("Get settings.")
        settings = {}
        settings[self.tgel['radiobutton def_self']] = self.tg.be.radiobutton(ui_name=self.tgel['radiobutton def_self']).value
        settings[self.tgel['radiobutton def_custom']] = self.tg.be.radiobutton(ui_name=self.tgel['radiobutton def_custom']).value
        settings[self.tgel['text def_issuer']] = self.tg.be.icon(attr=self.tgel['icon issuer'],num=2).text
        settings[self.tgel['text def_issue_to']] = self.tg.be.icon(attr=self.tgel['icon issued_to'],num=2).text
        settings[self.tgel['text def_expiration']] = self.tg.be.icon(attr=self.tgel['icon expiration'],num=2).text
        self.step.genInfo("Settings: %s." % settings)
        return settings
    
    def configDef(self):
        self.step.genStep("Add certificates: %s." % self.certs)
        self.orig_data = self.__getSettings()
        self.tg.uploadHTTPSCertificate(self.certs)
        self.tg.be.button(ui_name=self.tgel['button add_dlg_add']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        self.config_def_data = self.__getSettings()
    
    def configUsr(self):
        self.step.genStep("Add certificates: %s." % self.certs2)
        self.tg.uploadHTTPSCertificate(self.certs2)
        self.tg.be.button(ui_name=self.tgel['button add_dlg_add']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        self.config_usr_data = self.__getSettings()
        
    def verifyCancel(self):
        curr_data = self.__getSettings()
        assert_true(assertRecordsEqual(curr_data, self.orig_data))
        
    def verifySaveAs(self):
        curr_data = self.__getSettings()
        assert_true(assertRecordsEqual(curr_data, self.config_def_data))
    
    def verifySave(self):
        curr_data = self.__getSettings()
        assert_true(assertRecordsEqual(curr_data, self.config_usr_data))
        
    def test_TemplateGroupsHttpscertificateSaveCancel(self):
        self.tgSaveCancelTemp()
