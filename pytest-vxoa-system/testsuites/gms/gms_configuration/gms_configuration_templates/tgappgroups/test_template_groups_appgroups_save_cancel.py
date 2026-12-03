import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgappgroups,
    pytest.mark.test_template_groups_appgroups_save_cancel
]
class TestTemplateGroupsAppgroupsSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Application Groups Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_app_groups']
        self.tgel = self.tg.be.el['gms_templates_appgroups']
        
    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.tg.be.button(ui_name=self.tgel['button add_group']).click(1)
        self.tg.tb.set(value={self.tgel['table hdr_grpname']: genRandomChar("alphabet", 8)})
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
        
    def test_TemplateGroupsAppgroupsSaveCancel(self):
        self.tgSaveCancelTemp()
