import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_hardened_to_stateful_W2Lpt_Local_existFlow
]
class TestStatefulFirewallDualBridgeHardenedToStatefulW2LptLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31749: Dual bridge, change mode from hardened to stateful and check the W2L traffic, passthrough, local, flow exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])
        self.outin = [["pass-through", "pass-through"]]

    def cycle(self, tgdpIP, wanemId):
        self.expectedFlows = 1
        self.startFlowsTestingLocal(False, wanemId)
        self.setWanFirewall(1)  # Hardened
        self.expectedFlows = 0
        self.verifyFlows(tgdpIP, False, 0, wanemId)
        self.setWanFirewall(2)  # Stateful
        self.verifyFlows(tgdpIP, True, 0, wanemId)
        self.setWanFirewall(0)

    def test_StatefullFirewallDualBridgeHardenedToStatefulW2LptLocalExistFlow(self):
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']]]
        self.cycle(self.tgdpIPs[0], 0)
        self.tgdpIPs = [[self.tb_para['wanem2-eth1'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)
