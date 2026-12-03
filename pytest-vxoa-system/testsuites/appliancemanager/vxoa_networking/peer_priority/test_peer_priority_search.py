import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.peer_priority,
    pytest.mark.test_peer_priority_search
]
class TestPeerPrioritySearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    sel-1149:Verify the search function works well in the 'Peer Priority' page
    author: llei
    """
    def init(self):
        self.page = ConfPeerPriority()

    def before(self):
        for i in range(0,4):
            self.page.be.button(ui_name=self.page.el['button def_add_entry']).click(1)
            self.entry_val_orig = {self.page.el['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.page.el['table priority']: random.randint(1, 10)}
            self.page.tb.set(value=self.entry_val_orig)
        time.sleep(2)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.page.waitWaitingDialogInvisiable()

    def after(self):
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.page.waitWaitingDialogInvisiable()

    def test_peerPrioritySearch(self):
        self.vxoaTableSearchTemp()
        
            
        

