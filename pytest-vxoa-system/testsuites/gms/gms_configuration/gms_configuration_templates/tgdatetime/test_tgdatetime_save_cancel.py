import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgdatetime,
    pytest.mark.test_tgdatetime_save_cancel
]
class TestTGDateTimeSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Date/Time Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_datetime']
        self.tgel = self.tg.be.el['gms_templates_datetime']
        
    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.tg.be.radiobutton(ui_name=self.tgel['radiobutton ntp'], ignore_hidden=True).set(True)
        self.tg.tb.delete()
        self.tg.be.button(ui_name=self.tgel['button add'], ignore_hidden=True).click()
        self.tg.tb.set(value=[genIpAddr()[0], random.choice(['3','4'])])
        self.config_def_data = self.tg.tb.data()
    
    def configUsr(self):
        self.tg.tb.delete()
        self.tg.be.button(ui_name=self.tgel['button add'], ignore_hidden=True).click()
        self.tg.tb.set(value=[genIpAddr()[0], random.choice(['3','4'])])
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
        
    def test_TGDateTimeSaveCancel(self):
        self.tgSaveCancelTemp()
