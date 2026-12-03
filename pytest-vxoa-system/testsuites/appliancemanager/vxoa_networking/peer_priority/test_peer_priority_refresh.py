import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.peer_priority,
    pytest.mark.test_peer_priority_refresh
]
class TestPeerPriorityRefresh(VxoaTableRefreshTemp, unittest.TestCase):
    """
    sel-1152:Verify the Refresh function works well in the 'Peer Priority' page
    author: llei
    """
    def init(self):
        self.page = ConfPeerPriority()
        
    def test_PeerPriorityRefresh(self):
        self.vxoaTableRefreshTemp()

    def postData(self):
        peer_name = genRandomChar(str_type = "alphabet",length=6)
        weight = random.randint(1, 10)
        postdata = {peer_name: weight}
        appliancePost(RestURL.PEER_PRIORITY,postdata)

    def getRest(self):
        self.tb_rst = self.page.parseRest(applianceGet(RestURL.PEER_PRIORITY))
