import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.peer_priority,
    pytest.mark.test_peer_priority_peername_value
]
class TestPeerPriorityPeernameValue(unittest.TestCase):
    """
    sel-1153:Verify the values of 'Peer Name' equals to '/Peers'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfPeerPriority()

    def test_PeerPriorityPeernameValue(self):
        self.step.genStep("Add a new peer name")
        for i in range(0,4):
            self.page.be.button(ui_name=self.page.el['button def_add_entry']).click(1)
            self.entry_val_orig = {self.page.el['table peer_name']: genRandomChar(str_type = "alphabet",length=6),
                                self.page.el['table priority']: random.randint(1, 10)}
            self.page.tb.set(value=self.entry_val_orig)
        time.sleep(2)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep("Verity the values of peer name equals to /peer")
        peer_name_rst = applianceGet(RestURL.PEERS)
        peer_name_rest = list(peer_name_rst.keys())

        self.page.be.button(ui_name=self.page.el['button def_add_entry']).click(1)
        self.page.tb.set(value={self.page.el['table peer_name']: ''})
        peer_name_list = self.page.be.icon(attr=self.page.el['icon peer_name_values']).text
        peer_name_ui = peer_name_list.split('\n')

        self.step.genInfo("peer_name_rest==%s" % peer_name_rest)
        self.step.genInfo("peer_name_ui==%s" % peer_name_ui)
        assert_equal(sorted(peer_name_rest),sorted(peer_name_ui))

    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

