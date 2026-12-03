import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_peer_priority,
    pytest.mark.test_template_peer_priority_search
]
class TestTemplatePeerPrioritySearch(TGTableSearchTemp, unittest.TestCase):
    """
    sel-1159:Verify the search function works well in the 'Peer Priority' page
    author: llei
    """
    def init(self):
        self.temp = self.tg.el['link tn_peer_priority']
        self.tgel = self.tg.be.el['gms_templates_peer_priority']
        self.tg.tb(index=self.tgel['table peer_name'])

    def before(self):
        self.groupname = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group %s" % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.tg.switchTemplate(self.temp)

        self.step.genStep('Add testing data')
        for i in range(0,4):
            self.tg.be.button(ui_name=self.tgel['button def_add_entry'], section=self.tgel['text title']).click(1)
            self.entry_val_orig = {self.tgel['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.tgel['table priority']: random.randint(1, 10)}
            self.tg.tb.set(value=self.entry_val_orig)
        self.tg.be.button(ui_name=self.tg.el['button save'], section=self.panel).click(1)
        self.tg.waitWaitingDialogInvisiable()

    def after(self):
        self.tg.delTempGroup()

    def test_TgPeerPrioritySearch(self):
        self.tgTableSearchTemp()
