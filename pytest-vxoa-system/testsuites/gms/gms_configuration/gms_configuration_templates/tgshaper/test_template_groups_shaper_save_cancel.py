import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_template_groups_shaper_save_cancel
]
class TestTemplateGroupsShaperSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Shaper Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_shaper']
        self.tgel = self.tg.be.el['gms_templates_shaper']
        
    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.tg.tb.set(row=random.randint(1,10), value={self.tgel['table name']: genRandomChar("alphabet",6)})
        self.config_def_data = self.tg.tb.data()
    
    def configUsr(self):
        self.tg.tb.set(row=random.randint(1,10), value={self.tgel['table name']: genRandomChar("alphabet",6)})
        self.config_usr_data = self.tg.tb.data()
        
    def verifyCancel(self):
        self.step.genStep('Verify all the new setting is canceled.')
        curr_data = self.tg.tb.data()
        assert_true(assertRecordsEqual(curr_data, self.orig_data))
        
    def verifySaveAs(self):
        self.step.genStep('Verify the setting is updated successfully by "Save As".')
        curr_data = self.tg.tb.data()
        assert_true(assertRecordsEqual(curr_data, self.config_def_data))
    
    def verifySave(self):
        self.step.genStep('Verify the setting is updated successfully by "Save".')
        curr_data = self.tg.tb.data()
        assert_true(assertRecordsEqual(curr_data, self.config_usr_data))
        
    def test_TemplateGroupsShaperSaveCancel(self):
        self.tgSaveCancelTemp()
