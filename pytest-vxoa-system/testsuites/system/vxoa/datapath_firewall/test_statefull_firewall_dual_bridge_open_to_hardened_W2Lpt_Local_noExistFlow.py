import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_open_to_hardened_W2Lpt_Local_noExistFlow
]
class TestStatefulFirewallDualBridgeOpenToHardenedW2LptLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31728: Dual bridge, change the mode from open to hardened and check the W2L traffic, passthrough, local, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']],[self.tb_para['wanem2-eth1'],self.tb_para['TG2_DPIP']]]

    def cycle(self, tgdpIP, wid):
        self.setWanFirewall(1)
        self.expectedFlows = 0
        self.startFlowsTestingLocal(True, wanemId=wid)
        self.setWanFirewall(0)

    def test_StatefullFirewallDualBridgeOpenToHardenedW2LptLocalNoExistFlow(self):
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']]]
        self.cycle(self.tgdpIPs[0], 0)    # wanem1 -> tga1
        self.tgdpIPs = [[self.tb_para['wanem2-eth1'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)    # wanem2 -> tga2
