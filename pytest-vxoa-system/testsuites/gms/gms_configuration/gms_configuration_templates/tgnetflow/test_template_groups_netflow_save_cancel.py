import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnetflow,
    pytest.mark.test_template_groups_netflow_save_cancel
]
class TestTemplateGroupsNetflowSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Netflow Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_netflow']
        self.tgel = self.tg.be.el['gms_template_netflow']
        
    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.tg.be.checkbox(ui_name=self.tgel['checkbox flow_exp_en'], ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=self.tgel['button add'], ignore_hidden=True).click(1)
        self.tg.tb.set(value=[None, genIpAddr()[0], str(random.randint(1,65535))])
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
        
    def test_TemplateGroupsNetflowSaveCancel(self):
        self.tgSaveCancelTemp()
