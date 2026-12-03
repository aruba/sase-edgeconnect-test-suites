import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peer_priority_tab_edit_default_view
]
class TestPeerPriorityTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Peer Priority"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = PeerPrioritytab()
        self.report.vel = self.report.be.el['vxoa_conf_peer_priority']
        self.exp_btn_status = {self.report.vel['button def_add_entry']:True}
    
    def test_PeerPriorityTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
