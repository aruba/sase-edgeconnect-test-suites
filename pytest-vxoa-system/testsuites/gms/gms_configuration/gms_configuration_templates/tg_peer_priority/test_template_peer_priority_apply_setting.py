import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_peer_priority,
    pytest.mark.test_test_template_peer_priority_applySetting
]
class TestTemplatePeerPriorityApplySetting(TGApplySettingTemp,unittest.TestCase):
    """
    sel-1166:Verify 'apply' can work well in 'Peer Priority'
    author: llei
    """
    def init(self):
        self.report = PeerPrioritytab()
        self.tgel = self.tg.be.el['gms_templates_peer_priority']
        self.template_name = self.tg.el['link tn_peer_priority']
    
    def config(self):
        self.step.genStep('Add testing data')
        for i in range(0,4):
            self.tg.be.button(ui_name=self.tgel['button def_add_entry'], section=self.tgel['text title']).click(1)
            self.entry_val_orig = {self.tgel['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.tgel['table priority']: random.randint(1, 10)}
            self.tg.tb.set(value=self.entry_val_orig)
    
    def getTempRest(self):
        self.tg_rst1 = self.tg.parsePeerPriorityRest(self.rest1)
        self.tg_rst2 = self.tg.parsePeerPriorityRest(self.rest2)
        
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table appliance_name'],self.report.el['table peer_name'],self.report.el['table priority']], included=True)
        
    def getTempUI(self):
        self.temp_ui = self.tg.tb.data(columns=[''], included=False)
        
    def test_TemplatePeerPriorityApplySetting(self):
        self.tgApplySettingTemp()
