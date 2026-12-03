import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsaasoptmization,
    pytest.mark.test_template_groups_saasopt_save_cancel
]
class TestTemplateGroupssaasoptSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in saas-optimization Template
    author: zzhou
    """
    def init(self):
        self.temp = self.tg.el['link tn_saas_optimization']
        self.tgel = self.tg.be.el['gms_templates_saasoptimation']
        self.els = els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_saasoptimation"].items()))
        
    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.sec = self.tg.be.icon(attr=self.els["icon temp_cont"]).xpath
        self.tg.be.checkbox(ui_name=self.tgel['checkbox def_enable_saas_opt'],section=self.sec).set(True)
        self.app_name = 'Adobe'
        self.tg.be.inputbox(ui_name=self.els['inputbox def_search'], section=self.tg.tb.table, ignore_hidden=True).set(self.app_name)
        neg_value = {self.els['table hdr_optimize']:True}
        self.tg.tb.set(row=1,value=neg_value)
        self.tg.be.inputbox(ui_name=self.els['inputbox def_search'], section=self.tg.tb.table, ignore_hidden=True).set('\ue007')
        time.sleep(1)
        self.config_def_data = self.tg.tb.data()
        
    def configUsr(self):
        self.tg.be.checkbox(ui_name=self.tgel['checkbox def_enable_saas_opt'],section=self.sec).set(False)
        self.tg.be.inputbox(ui_name=self.els['inputbox def_search'], section=self.tg.tb.table, ignore_hidden=True).set(self.app_name)
        usr_value = {self.els['table hdr_advertise']:True}
        self.tg.tb.set(row=1,value=usr_value)
        self.tg.be.inputbox(ui_name=self.els['inputbox def_search'], section=self.tg.tb.table, ignore_hidden=True).set('\ue007')
        time.sleep(1)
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
        
    def test_TemplateGroupssaasoptSaveCancel(self):
        self.tgSaveCancelTemp()
