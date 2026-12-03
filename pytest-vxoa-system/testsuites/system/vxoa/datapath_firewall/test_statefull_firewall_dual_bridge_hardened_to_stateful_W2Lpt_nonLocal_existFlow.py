import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_hardened_to_stateful_W2Lpt_nonLocal_existFlow
]
class TestStatefulFirewallDualBridgeHardenedToStatefulW2LptnonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31732: Dual bridge, change mode from hardened to stateful and check the W2L traffic, passthrough, non local, flow exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG5", "TG1", "TG6", "TG2"])
        #self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']],[self.tb_para['TG6_DPIP'],self.tb_para['TG2_DPIP']]]
        #self.outin = [["pass-through", "pass-through"],["pass-through", "pass-through"]]
        self.outin = [["pass-through", "pass-through"]]

    def cycle(self, tgdpIP):
        self.expectedFlows = 1
        self.startFlowsTesting(False)
        self.setWanFirewall(1)  # Hardened
        self.expectedFlows = 0
        self.abortFlows()
        self.verifyFlows(tgdpIP, False)
        self.setWanFirewall(2)  # Stateful
        self.verifyFlows(tgdpIP, True)
        self.setWanFirewall(0)

    def test_StatefullFirewallDualBridgeHardenedToStatefulW2LptnonLocalExistFlow(self):
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tgc1 -> tga1
        self.tgdpIPs = [[self.tb_para['TG6_DPIP'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tgc2 -> tga2
