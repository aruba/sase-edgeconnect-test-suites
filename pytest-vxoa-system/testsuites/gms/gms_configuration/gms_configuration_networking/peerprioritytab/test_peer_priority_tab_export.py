import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.peerprioritytab,
    pytest.mark.test_peer_priority_tab_export
]
class TestPeerPriorityTabExport(ReportExportTemp,unittest.TestCase):
    """
    sel-1157:Verify the Export function works well in the 'Peer Priority' page
    author: llei
    """
    def init(self):
        self.report = PeerPrioritytab()
        self.file_name = 'peerPriorityReport-%m-%d-%Y.csv'
        self.file_title = 'Peer Priority Report'

    def config(self):
        self.tgels = self.tg.be.el['gms_templates']
        self.step.genStep("Switch to '%s' template" % self.tgels["link tn_peer_priority"])
        self.tg.switchTemplate(self.tgels["link tn_peer_priority"])

        peer_priority_el = self.tg.be.el['gms_templates_peer_priority']

        self.tg.be.button(ui_name=peer_priority_el['button def_add_entry']).click(1)
        name = genRandomChar("alphabet",length=8)
        weight = str( random.randint(1,10))
        self.entry_val_orig = {peer_priority_el['table peer_name']:name,
                               peer_priority_el['table priority']:weight}
        self.tg.tb.set(value=self.entry_val_orig)

    def test_PeerPriorityTabExport(self):
        self.reportExportTemp(config_req = True)
