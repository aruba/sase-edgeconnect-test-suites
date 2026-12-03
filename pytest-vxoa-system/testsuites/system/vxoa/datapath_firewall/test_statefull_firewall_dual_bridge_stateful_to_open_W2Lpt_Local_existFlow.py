import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_stateful_to_open_W2Lpt_Local_existFlow
]
class TestStatefulFirewallDualBridgeStatefulToOpenW2LptLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31757: Dual bridge, change the mode from stateful to open and check the W2L traffic, passthrough, local, flow exist -> allow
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
        self.expectedTCPFlows = 1
        self.startFlowsTestingLocal(False, wanemId)
        self.setWanFirewall(2)  # Stateful
        self.expectedFlows = 0
        self.expectedTCPFlows = 0
        self.verifyFlows(tgdpIP, False, 0, wanemId)
        self.setWanFirewall(0)  # Open
        self.expectedFlows = 1
        self.expectedTCPFlows = 0
        self.verifyFlows(tgdpIP, True, 0, wanemId)

    def test_StatefullFirewallDualBridgeStatefulToOpenW2LptLocalExistFlow(self):
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']]]
        self.cycle(self.tgdpIPs[0], 0)
        self.tgdpIPs = [[self.tb_para['wanem2-eth1'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)
