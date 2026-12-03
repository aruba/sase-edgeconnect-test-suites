import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_hardened_to_stateful_W2Lpt_nonLocal_noExistFlow
]
class TestStatefulFirewallDualIlrmHardenedToStatefulW2LptNonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31135: Dual ILRM, change mode from hardened to stateful and check the W2L traffic, passthrough, non local, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']],[self.tb_para['TG2_DPIP'], self.tb_para['TG4_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]
        self.expectedFlows = 0
    
    def cycle(self):
        self.setWanFirewall(1)  # Hardened
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.setWanFirewall(0)
    
    def test_StatefullFirewallDualIlrmHardenedToStatefulW2LptNonLocalNoExistFlow(self):
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']]]
        self.cycle()
        self.tgdpIPs = [[self.tb_para['TG2_DPIP'], self.tb_para['TG4_DPIP']]]
        self.cycle()
