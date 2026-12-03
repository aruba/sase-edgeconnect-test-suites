import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgcli,
    pytest.mark.test_template_groups_CLI_save_cancel
]
class TestTemplateGroupsSystemSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS CLI Template
    author: llei
    """
    def init(self):
        self.temp = self.tg.el['link tn_cli']
        self.tgel = self.tg.be.el['gms_templates_cli']
        
    def configDef(self):
        self.orig_data1 = self.tg.be.textarea(ui_name=self.tgel['textarea clicommands']).value
        self.config_def_data1 = genRandomChar(str_type = "alphabet",length=3)
        self.tg.be.textarea(ui_name=self.tgel['textarea clicommands']).set(self.config_def_data1)
    
    def configUsr(self):
        self.config_usr_data1 = genRandomChar(str_type = "alphabet",length=10)
        self.tg.be.textarea(ui_name=self.tgel['textarea clicommands']).set(self.config_usr_data1)
        
    def verifyCancel(self):
        curr_data1 = self.tg.be.textarea(ui_name=self.tgel['textarea clicommands']).value.strip()
        assert_equal(curr_data1, self.orig_data1)
        
    def verifySaveAs(self):
        curr_data1 = self.tg.be.textarea(ui_name=self.tgel['textarea clicommands']).value.strip()
        self.step.genInfo('curr_data1 === %s' % curr_data1)
        self.step.genInfo('self.config_def_data1 === %s' % self.config_def_data1)
        assert_equal(curr_data1, self.config_def_data1)
    
    def verifySave(self):
        curr_data1 = self.tg.be.textarea(ui_name=self.tgel['textarea clicommands']).value.strip()
        assert_equal(curr_data1, self.config_usr_data1)
        
    def test_TemplateGroupsCLISaveCancel(self):
        self.tgSaveCancelTemp()
