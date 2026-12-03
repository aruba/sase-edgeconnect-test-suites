import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peerprioritytab_edit_cancel
]
class TestPeerPriorityTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Peer Priority tab works well.
    author: yizhang
    """
    def init(self):
        self.report = PeerPrioritytab()
        self.report.vel = self.report.be.el['vxoa_conf_peer_priority']
    
    def extra(self):
        self.report.vtb = self.report.tb(table=self.edit_section)
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_entry']).click()
        self.report.vtb.set(value=[genRandomChar('alphabet', 8), random.randint(1,100)])

    def getSettings(self):
        settings = []
        settings.append(self.report.vtb.data())
        return settings
        
    def test_PeerPriorityTabEditCancel(self):
        self.gmsEditCancelTemp()
