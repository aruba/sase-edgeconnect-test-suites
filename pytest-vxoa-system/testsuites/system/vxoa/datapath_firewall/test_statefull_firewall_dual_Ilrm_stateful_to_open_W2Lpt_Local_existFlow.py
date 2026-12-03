import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_stateful_to_open_W2Lpt_Local_existFlow
]
class TestStatefulFirewallDualIlrmStatefulToOpenW2LptLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31191: Dual ILRM, change mode from stateful to open and check the W2L traffic, passthrough, local, flow exist -> allow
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
        
    def test_StatefullFirewallDualIlrmStatefulToOpenW2LptLocalExistFlow(self):
        self.tgdpIPs = [[self.tb_para['wanem1-eth2'], self.tb_para['TG3_DPIP']]]
        self.cycle(self.tgdpIPs[0], 0)
        self.tgdpIPs = [[self.tb_para['wanem2-eth2'], self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)
