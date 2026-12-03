import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_vrrp,
    pytest.mark.test_tgvrrp_save_cancel
]
class TestTGVRRPSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS VRRP Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_vrrp']
        self.tgel = self.tg.be.el['gms_templates_vrrp']
        
    def configDef(self):
        self.orig_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        self.orig_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox preemption'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        self.def_data1 = str(random.randint(1,100))
        self.def_data2 = not self.orig_data2
        self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).set(self.def_data1)
        self.tg.be.checkbox(ui_name=self.tgel['checkbox preemption'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).set(self.def_data2)
        
    def configUsr(self):
        self.usr_data1 = str(random.randint(101,255))
        self.usr_data2 = not self.def_data2
        self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).set(self.usr_data1)
        self.tg.be.checkbox(ui_name=self.tgel['checkbox preemption'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).set(self.usr_data2)
        
    def verifyCancel(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        curr_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox preemption'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        assert_equal(curr_data1, self.orig_data1)
        assert_equal(curr_data2, self.orig_data2)
        
    def verifySaveAs(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        curr_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox preemption'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        assert_equal(curr_data1, self.def_data1)
        assert_equal(curr_data2, self.def_data2)
    
    def verifySave(self):
        curr_data1 = self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        curr_data2 = self.tg.be.checkbox(ui_name=self.tgel['checkbox preemption'], section=self.tg.be.icon(attr=self.tgel['icon input_section']).xpath).value
        assert_equal(curr_data1, self.usr_data1)
        assert_equal(curr_data2, self.usr_data2)
        
    def test_TGVRRPSaveCancel(self):
        self.tgSaveCancelTemp()
