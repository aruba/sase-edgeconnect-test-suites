import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_stateful_to_open_W2Lpt_Local_noExistFlow
]
class TestStatefulFirewallDualBridgeStatefulToOpenW2LptLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31758: Dual bridge, change the mode from stateful to open and check the W2L traffic, passthrough, local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])
        self.outin = [["pass-through", "pass-through"]]

    def cycle(self, wanemId):
        self.setWanFirewall(2)  # Stateful
        self.setWanFirewall(0)  # Open
        self.startFlowsTestingLocal(True, wanemId)

    def test_StatefullFirewallDualBridgeStatefulToOpenW2LptLocalNoExistFlow(self):
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']]]
        self.cycle(0)
        self.tgdpIPs = [[self.tb_para['wanem2-eth1'], self.tb_para['TG2_DPIP']]]
        self.cycle(1)
