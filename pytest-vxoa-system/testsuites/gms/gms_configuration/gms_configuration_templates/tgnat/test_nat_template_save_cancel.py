import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.test_TgNatSaveCancel
]
class TestTgNatSaveCancel(TGSaveCancelTemp, unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS NAT Template
    author: bdong
    """
    def init(self):
        self.temp = self.tg.el['link tn_nat']
        self.tgel = self.tg.be.el['gms_templates_nat']
    
    def clickNatAdvIcon(self):
        ctn_sec = self.tg.be.icon(attr=self.tgel['icon ctn_sec']).xpath
        self.tg.be.icon(attr=self.tgel['icon adv_btn'], section=ctn_sec).click()
        
    def refindElmt(self):
        ctn_sec = self.tg.be.icon(attr=self.tgel['icon ctn_sec']).xpath
        basic_sec = self.tg.be.icon(attr=self.tgel['icon basic_ctn']).xpath
        adv_sec = self.tg.be.icon(attr=self.tgel['icon ad_content'], section=ctn_sec)
        self.cbx_nai = self.tg.be.checkbox(ui_name=self.tgel['text nai'], axes='following-sibling', section=basic_sec)
        self.cbx_nai_fb = self.tg.be.checkbox(ui_name=self.tgel['text fallback'], axes='following-sibling', section=basic_sec)
        self.cbx_nao = self.tg.be.checkbox(ui_name=self.tgel['text nao'], axes='following-sibling', section=basic_sec)
        self.cbx_nao_fb = self.tg.be.checkbox(ui_name=self.tgel['text nao'], axes='following-sibling', num=2, section=basic_sec)
        
    def save(self):
        self.save_btn.click(1)
        self.tg.waitWaitingDialogInvisiable()
        time.sleep(2)
        self.refindElmt()
        
    def saveas(self):
        self.saveas_btn.click(1)
        self.tg.be.inputbox(ui_name=self.tg.el['inputbox tg_name']).set(genRandomChar("alphabet", 8))
        self.tg.be.button(ui_name=self.tg.el['button save'], section=self.tg.el['section createtg']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        self.refindElmt()
        
    def cancel(self):
        self.cancel_btn.click(5)
        self.refindElmt()
        
    def configDef(self):
        self.orig_val = [self.cbx_nai.value, self.cbx_nai_fb.value, self.cbx_nao.value, self.cbx_nao_fb.value]
        self.cbx_nai.set(True)
        self.cbx_nai_fb.set(True)
        self.cbx_nao.set(True)
        self.cbx_nao_fb.set(True)
        self.def_val = [True, True, True, True]
        self.orig_data = self.tg.tb.data()
        self.tg.be.button(ui_name=self.tgel['button add_rule']).click(1)
        self.tg.tb.set(value={self.tgel['table hdr_pri']: random.randint(1000, 9999)})
        self.config_def_data = self.tg.tb.data()
    
    def configUsr(self):
        self.cbx_nai.set(False)
        self.cbx_nai_fb.set(False)
        self.cbx_nao.set(False)
        self.cbx_nao_fb.set(False)
        self.config_usr_val = [False, False, False, False]
        self.tg.tb.delete()
        self.config_usr_data = self.tg.tb.data()
        
    def verifyCancel(self):
        curr_val = [self.cbx_nai.value, self.cbx_nai_fb.value, self.cbx_nao.value, self.cbx_nao_fb.value]
        curr_data = self.tg.tb.data()
        assert_equal(curr_val, self.orig_val)
        assert_true(assertRecordsEqual(curr_data, self.orig_data))
        
    def verifySaveAs(self):
        curr_val = [self.cbx_nai.value, self.cbx_nai_fb.value, self.cbx_nao.value, self.cbx_nao_fb.value]
        curr_data = self.tg.tb.data()
        assert_equal(curr_val, self.def_val)
        assert_true(assertRecordsEqual(curr_data, self.config_def_data))
    
    def verifySave(self):
        curr_val = [self.cbx_nai.value, self.cbx_nai_fb.value, self.cbx_nao.value, self.cbx_nao_fb.value]
        curr_data = self.tg.tb.data()
        assert_equal(curr_val, self.config_usr_val)
        assert_true(assertRecordsEqual(curr_data, self.config_usr_data))
        
    def test_TgNatSaveCancel(self):
        self.tgSaveCancelTemp()
