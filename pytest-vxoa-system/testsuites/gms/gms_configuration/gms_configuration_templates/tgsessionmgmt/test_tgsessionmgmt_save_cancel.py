import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsessionmgmt,
    pytest.mark.test_tgsessionmgmt_save_cancel
]
class TestTGSessionMgmtSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Session Management Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_session_mgmt']
        self.tgel = self.tg.be.el['gms_templates_session_mgmt']
        
    def configDef(self):
        self.orig_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).value
        self.orig_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox max_session'], axes="following-sibling", ignore_hidden=True).value
        self.config_def_data1 = str(random.choice(list(range(0,61))))
        self.config_def_data2 = str(random.choice(list(range(5,51))))
        self.tg.be.inputbox(ui_name=self.tgel['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).set(self.config_def_data1)
        self.tg.be.inputbox(ui_name=self.tgel['inputbox max_session'], axes="following-sibling", ignore_hidden=True).set(self.config_def_data2)
        time.sleep(1)
    
    def configUsr(self):
        self.config_usr_data1 = str(random.choice(list(range(0,61))))
        self.config_usr_data2 = str(random.choice(list(range(5,51))))
        self.tg.be.inputbox(ui_name=self.tgel['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).set(self.config_usr_data1)
        self.tg.be.inputbox(ui_name=self.tgel['inputbox max_session'], axes="following-sibling", ignore_hidden=True).set(self.config_usr_data2)
        time.sleep(1)
        
    def verifyCancel(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).value
        curr_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox max_session'], axes="following-sibling", ignore_hidden=True).value
        assert_equal(curr_data1, self.orig_data1)
        assert_equal(curr_data2, self.orig_data2)
        
    def verifySaveAs(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).value
        curr_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox max_session'], axes="following-sibling", ignore_hidden=True).value
        assert_equal(curr_data1, self.config_def_data1)
        assert_equal(curr_data2, self.config_def_data2)
    
    def verifySave(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).value
        curr_data2 = self.tg.be.inputbox(ui_name=self.tgel['inputbox max_session'], axes="following-sibling", ignore_hidden=True).value
        assert_equal(curr_data1, self.config_usr_data1)
        assert_equal(curr_data2, self.config_usr_data2)
        
    def test_TGSessionMgmtSaveCancel(self):
        self.tgSaveCancelTemp()
