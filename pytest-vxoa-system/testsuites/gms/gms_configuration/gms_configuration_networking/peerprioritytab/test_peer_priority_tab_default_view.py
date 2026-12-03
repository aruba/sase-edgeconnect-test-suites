import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peer_priority_tab_default_view
]
class TestPeerPriorityTabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    sel-1154:Verify the default view of "Peer Priority" is correct
    author: llei
    """
    def init(self):
        self.report = PeerPrioritytab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
        self.el_section = self.report.el['text def_title']

    def test_peerPriorityTabDefaultView(self):
        self.reportDefaultViewTemp()
            
        

