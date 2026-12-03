import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_open_to_hardened_W2Lpt_Local_noExistFlow
]
class TestStatefulFirewallDualIlrmOpenToHardenedW2LptLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31120: Dual ILRM, change the mode from open to hardened and check the W2L traffic, passthrough, local, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG4"])
        self.tgdpIPs = [[self.tb_para['wanem1-eth2'], self.tb_para['TG3_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]

    def cycle(self, tgdpIP, wid):
        self.setWanFirewall(1)
        self.expectedFlows = 0
        self.startFlowsTestingLocal(True, wanemId=wid)
        self.setWanFirewall(0)

    def test_StatefullFirewallDualIlrmOpenToHardenedW2LptLocalNoExistFlow(self):
        self.cycle(self.tgdpIPs[0], 0)    # wanem1 -> tgb1
        self.tgdpIPs = [[self.tb_para['wanem2-eth2'], self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)    # wanem2 -> tgb2
