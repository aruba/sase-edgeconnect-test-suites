import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.peer_priority,
    pytest.mark.test_peer_priority_default_view
]
class TestPeerPriorityDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    sel-1148:Verify the default view of "Peer Priority" is correct
    author: llei
    """
    def init(self):
        self.page = ConfPeerPriority()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False,
                               self.page.el['button def_add_entry']:True}
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon peer_section']).xpath

    def el_is_displayed(self):
        refresh_btn = self.page.be.button(ui_name=self.page.el['button refresh'])
        assert_true(refresh_btn.is_displayed and refresh_btn.is_enabled())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox def_search']).is_displayed())
        
    def test_peerPriorityDefaultView(self):
        self.vxoaDefaultViewTemp()
        
            
        

