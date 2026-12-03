import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_hardened_to_stateful_W2Lpt_Local_existFlow
]
class TestStatefulFirewallDualIlrmHardenedToStatefulW2LptLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31179: Dual ILRM, change mode from hardened to stateful and check the W2L traffic, passthrough, local, flow exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG4"])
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
        
    def test_StatefullFirewallDualIlrmHardenedToStatefulW2LptLocalExistFlow(self):
        self.tgdpIPs = [[self.tb_para['wanem1-eth2'], self.tb_para['TG3_DPIP']]]
        self.cycle(self.tgdpIPs[0], 0)
        self.tgdpIPs = [[self.tb_para['wanem2-eth2'], self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)
