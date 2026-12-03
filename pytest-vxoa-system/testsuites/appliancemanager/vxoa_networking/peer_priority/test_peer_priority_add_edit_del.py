import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.peer_priority,
    pytest.mark.test_peer_priority_add_edit_del
]
class TestPeerPriorityAddEditDel(VxoaTableAddEditDelTemp, unittest.TestCase):
    """
     sel-1150:Verify add,edit,del peer works well in the 'Peer Priority' page
    author: llei
    """
    def init(self):
        self.page = ConfPeerPriority()
        self.entry_val_orig = [{self.page.el['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.page.el['table priority']:str(random.randint(1, 10))},
                               {self.page.el['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.page.el['table priority']:str(random.randint(1, 10))}]
        self.entry_val_edit = [{self.page.el['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.page.el['table priority']: str(random.randint(1, 10))},
                               {self.page.el['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.page.el['table priority']:str(random.randint(1, 10))}]

    def getRest(self):
        self.tb_rst = self.page.parseRest(applianceGet(RestURL.PEER_PRIORITY))

    def saveSettings(self):
        time.sleep(2)
        self.step.genStep('Save settings and refresh page.')
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.page.waitWaitingDialogInvisiable(10)
        assert_true(self.page.be.text(ui_name=self.page.el['text successful_msg']).is_displayed())
        Sel().refresh()
        time.sleep(5)

    def restore(self):
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.page.waitWaitingDialogInvisiable()

    def test_peerPriorityAddEditDel(self):
        self.vxoaTableAddEditDelTemp()
        
            
        

