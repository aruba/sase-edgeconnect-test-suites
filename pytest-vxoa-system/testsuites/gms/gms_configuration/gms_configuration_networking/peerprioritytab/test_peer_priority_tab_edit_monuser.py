import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peer_priority_tab_edit_monuser
]
class TestPeerPrioritytabEditMonuser(ReportEditMonUserTemp, unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in "Peer Priority" tab
    author: zzhou
    """
    def init(self):
        self.report = PeerPrioritytab()
    
    def test_peerPriorityTabEditMonuser(self):
        self.reportEditMonUserTemp()
