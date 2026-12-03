import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_open_to_hardened_W2Lpt_Local_existFlow
]
class TestStatefulFirewallDualBridgeOpenToHardenedW2LptLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31727: Dual bridge, change the mode from open to hardened and check the W2L traffic, passthrough, local, flow exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]

    def cycle(self, tgdpIP, wid):
        self.expectedFlows = 1
        self.startFlowsTestingLocal(False, wid)
        self.setWanFirewall(1)
        self.expectedFlows = 0
        self.verifyFlows(tgdpIP, True, wanemId=wid)
        self.setWanFirewall(0)

    def test_StatefullFirewallDualBridgeOpenToHardenedW2LptLocalExistFlow(self):
        self.cycle(self.tgdpIPs[0], 0)    # wanem1 -> tgb1
        self.tgdpIPs = [[self.tb_para['wanem2-eth1'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)    # wanem2 -> tgb2
