import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_W2Lpt_hardened_noExistFlow
]
class TestStatefulFirewallDualBridgeW2LptHardenedNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30831:Dual Bridge,W2L passthrough, hardened, no flow -> drop
    author: xtu
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG5", "TG1", "TG6", "TG2"])
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']],[self.tb_para['TG6_DPIP'],self.tb_para['TG2_DPIP']]]
        self.expectedFlows = 0

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(1)
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallDualBridgeW2LptHardenedNoExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
