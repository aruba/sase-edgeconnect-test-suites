import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_W2Lpt_SFW_Local_noExistFlow
]
class TestStatefulFirewallDualBridgeW2LptSFWLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30828:Dual Bridge,W2L passthrough, local traffic, SFW, flow doesn't exist -> drop
    author: xtu
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']],[self.tb_para['wanem2-eth1'],self.tb_para['TG2_DPIP']]]
        self.expectedFlows = 0

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(2)
        self.startFlowsTestingLocal()
        self.after()

    def test_StatefullFirewallDualBridgeW2LptSFWLocalNoExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
