import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peerprioritytab_edit_apply
]
class TestPeerPriorityTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Peer Priority Tab works well.
    author: llei
    """

    def init(self):
        self.report = PeerPrioritytab()
        self.report.vel = self.report.be.el['vxoa_conf_peer_priority']

    def config(self):
        peer_name = genRandomChar('alphabet', 8)
        priority = random.randint(1, 100)

        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry']).click()

        self.report.vtb.set(value=[peer_name, priority])
        self.conf_settings = [self.app_name, peer_name, str(priority)]

    def test_PeerPriorityTabEditApply(self):
        self.gmsEditApplyTemp()
