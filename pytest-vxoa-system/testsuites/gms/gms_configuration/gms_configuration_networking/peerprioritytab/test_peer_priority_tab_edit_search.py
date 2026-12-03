import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peer_priority_tab_edit_search
]
class TestPeerPriorityTabEditSearch(ReportEditSearchTemp, unittest.TestCase):
    """
    Verify "search" field can filter correctly after click edit
    author: zzhou
    """
    def init(self):
        self.report = PeerPrioritytab()
        self.search_column= self.report.el['table peer_name']
        self.report.vel = self.report.be.el['vxoa_conf_peer_priority']

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)
        self.report.vtb.set(row=1,value={self.report.el['table peer_name']:genRandomChar('alphabet', 12), self.report.el['table priority']:'1'})
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)
        self.report.vtb.set(row=1,value={self.report.el['table peer_name']:genRandomChar('alphabet', 12), self.report.el['table priority']:'1'})

    def restore(self):
        self.report.vtb.delete()
        
    def test_peerPriorityTabEditSearch(self):
        self.reportEditSearchTemp()
