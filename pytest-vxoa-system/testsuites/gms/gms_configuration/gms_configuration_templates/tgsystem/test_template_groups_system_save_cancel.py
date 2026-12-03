import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsystem,
    pytest.mark.test_template_groups_system_save_cancel
]
class TestTemplateGroupsSystemSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS System Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_system']
        self.tgel = self.tg.be.el['gms_templates_system']
        
    def configDef(self):
        self.orig_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox metric']).value
        self.orig_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox ip_id_opt']).value
        self.config_def_data1 = str(random.randint(0,100))
        self.config_def_data2 = not self.orig_data2
        self.tg.be.inputbox(ui_name=self.tgel['inputbox metric']).set(self.config_def_data1)
        self.tg.be.checkbox(ui_name=self.tgel['checkbox ip_id_opt']).set(self.config_def_data2)
    
    def configUsr(self):
        self.config_usr_data1 = str(random.randint(0,100))
        self.config_usr_data2 = not self.config_def_data2
        self.tg.be.inputbox(ui_name=self.tgel['inputbox metric']).set(self.config_usr_data1)
        self.tg.be.checkbox(ui_name=self.tgel['checkbox ip_id_opt']).set(self.config_usr_data2)
        
    def verifyCancel(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox metric']).value
        curr_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox ip_id_opt']).value
        assert_equal(curr_data1, self.orig_data1)
        assert_equal(curr_data2, self.orig_data2)
        
    def verifySaveAs(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox metric']).value
        curr_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox ip_id_opt']).value
        assert_equal(curr_data1, self.config_def_data1)
        assert_equal(curr_data2, self.config_def_data2)
    
    def verifySave(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox metric']).value
        curr_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox ip_id_opt']).value
        assert_equal(curr_data1, self.config_usr_data1)
        assert_equal(curr_data2, self.config_usr_data2)
        
    def test_TemplateGroupsSystemSaveCancel(self):
        self.tgSaveCancelTemp()
