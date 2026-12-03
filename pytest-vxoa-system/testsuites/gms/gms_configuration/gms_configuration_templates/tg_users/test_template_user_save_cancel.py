import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_users,
    pytest.mark.test_template_user_save_cancel
]
class TestTemplateGroupsUsersSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Default Users Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_users']
        self.tgel = self.tg.be.el['gms_templates_users']
        self.pwd = self.drive_data['valid_pwd'][0]
        
    def configDef(self):
        self.orig_data = self.tg.be.checkbox(ui_name=self.tgel['checkbox cli_enable']).value
        self.config_def_data = not self.orig_data
        self.tg.be.checkbox(ui_name=self.tgel['checkbox cli_enable']).set(self.config_def_data)
        if self.config_def_data:
            cli_pwd = self.pwd
            self.tg.be.inputbox(ui_name=self.tgel['inputbox cli_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.tgel['icon sec_content']).xpath).set(cli_pwd)
            self.tg.be.inputbox(ui_name=self.tgel['inputbox cli_confirm_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.tgel['icon sec_content']).xpath).set(cli_pwd)
        time.sleep(5)
    
    def configUsr(self):
        self.config_usr_data = not self.config_def_data
        self.tg.be.checkbox(ui_name=self.tgel['checkbox cli_enable']).set(self.config_usr_data)
        if self.config_usr_data:
            cli_pwd = self.pwd
            self.tg.be.inputbox(ui_name=self.tgel['inputbox cli_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.tgel['icon sec_content']).xpath).set(cli_pwd)
            self.tg.be.inputbox(ui_name=self.tgel['inputbox cli_confirm_pwd'],axes='following-sibling',section=self.tg.be.icon(attr=self.tgel['icon sec_content']).xpath).set(cli_pwd)
        
    def verifyCancel(self):
        curr_data = self.tg.be.checkbox(ui_name=self.tgel['checkbox cli_enable']).value
        assert_equal(curr_data, self.orig_data)
        
    def verifySaveAs(self):
        curr_data = self.tg.be.checkbox(ui_name=self.tgel['checkbox cli_enable']).value
        assert_equal(curr_data, self.config_def_data)
    
    def verifySave(self):
        curr_data = self.tg.be.checkbox(ui_name=self.tgel['checkbox cli_enable']).value
        assert_equal(curr_data, self.config_usr_data)
        
    def test_TemplateGroupsUsersSaveCancel(self):
        self.tgSaveCancelTemp()
