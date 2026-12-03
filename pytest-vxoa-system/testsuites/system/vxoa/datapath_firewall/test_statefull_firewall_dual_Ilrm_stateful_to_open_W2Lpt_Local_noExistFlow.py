import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_stateful_to_open_W2Lpt_Local_noExistFlow
]
class TestStatefulFirewallDualIlrmStatefulToOpenW2LptLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31192: Dual ILRM, change mode from stateful to open and check the W2L traffic, passthrough, local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG4"])
        self.outin = [["pass-through", "pass-through"]]
    
    def cycle(self, wanemId):
        self.setWanFirewall(2)  # Stateful
        self.setWanFirewall(0)  # Open
        self.startFlowsTestingLocal(True, wanemId)
        
    def test_StatefullFirewallDualIlrmStatefulToOpenW2LptLocalNoExistFlow(self):
        self.tgdpIPs = [[self.tb_para['wanem1-eth2'], self.tb_para['TG3_DPIP']]]
        self.cycle(0)
        self.tgdpIPs = [[self.tb_para['wanem2-eth2'], self.tb_para['TG4_DPIP']]]
        self.cycle(1)
