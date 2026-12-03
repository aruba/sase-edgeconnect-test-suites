import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_peer_priority,
    pytest.mark.test_template_peer_priority_save_cancel
]
class TestTemplatePeerPrioritySaveCancel(TGSaveCancelTemp, unittest.TestCase):
    """
    sel-1160:Verify 'save' 'cancel' button works well in the 'Peer Priority' page - add,edit,del peer
    author: llei
    """
    def init(self):
        self.temp = self.tg.el['link tn_peer_priority']
        self.tgel = self.tg.be.el['gms_templates_peer_priority']
        self.tg.tb(index=self.tgel['table peer_name'])

    def configDef(self):
        self.orig_data = self.tg.tb.data()
        self.step.genStep('Add testing data')
        for i in range(0,4):
            self.tg.be.button(ui_name=self.tgel['button def_add_entry'], section=self.tgel['text title']).click(1)
            self.entry_val_orig = {self.tgel['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.tgel['table priority']: random.randint(1, 10)}
            self.tg.tb.set(value=self.entry_val_orig)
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

    def test_TgPeerPrioritySaveCancel(self):
        self.tgSaveCancelTemp()
