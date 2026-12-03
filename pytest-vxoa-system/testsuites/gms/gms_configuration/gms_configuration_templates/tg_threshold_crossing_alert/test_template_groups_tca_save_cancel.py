import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_threshold_crossing_alert,
    pytest.mark.test_template_groups_tca_save_cancel
]
class TestTemplateGroupsTCASaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Threshold Crossing Alert Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_tca']
        self.tgel = self.tg.be.el['gms_templates_tca']
        
    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.length = len(self.orig_data)
        for i in range(self.length):
            if self.tg.tb.select(row=i+1, column=self.tgel['table rising_time'])['editable']:
                self.tg.tb.set(value={self.tgel['table rising_time']:random.randint(1,100)})
            if self.tg.tb.select(row=i+1, column=self.tgel['table falling_time'])['editable']:
                self.tg.tb.set(value={self.tgel['table falling_time']:random.randint(1,100)})
        self.config_def_data = self.tg.tb.data()
    
    def configUsr(self):
        for i in range(self.length):
            if self.tg.tb.select(row=i+1, column=self.tgel['table rising_time'])['editable']:
                self.tg.tb.set(value={self.tgel['table rising_time']:random.randint(1,100)})
            if self.tg.tb.select(row=i+1, column=self.tgel['table falling_time'])['editable']:
                self.tg.tb.set(value={self.tgel['table falling_time']:random.randint(1,100)})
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
        
    def test_TemplateGroupsTCASaveCancel(self):
        self.tgSaveCancelTemp()
