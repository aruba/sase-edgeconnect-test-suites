import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_hardened_to_stateful_W2Lpt_nonLocal_noExistFlow
]
class TestStatefulFirewallDualBridgeHardenedToStatefulW2LptnonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31748: Dual bridge, change mode from hardened to stateful and check the W2L traffic, passthrough, non local, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG5", "TG1", "TG6", "TG2"])
        self.outin = [["pass-through", "pass-through"]]
        self.expectedFlows = 0

    def cycle(self):
        self.setWanFirewall(1)  # Hardened
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.setWanFirewall(0)

    def test_StatefullFirewallDualBridgeHardenedToStatefulW2LptnonLocalNoExistFlow(self):
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']]]
        self.cycle()    # tgc1 -> tga1
        self.tgdpIPs = [[self.tb_para['TG6_DPIP'], self.tb_para['TG2_DPIP']]]
        self.cycle()    # tgc2 -> tga2
