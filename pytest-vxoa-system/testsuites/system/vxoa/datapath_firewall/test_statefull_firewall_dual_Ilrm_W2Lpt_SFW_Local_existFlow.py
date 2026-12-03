import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_W2Lpt_SFW_Local_existFlow
]
class TestStatefulFirewallDualIlrmW2LptSFWLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30759:Dual ILRM,W2L passthrough, local traffic, SFW, flow exist -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG4"])
        #self.tgdpIPs = [[self.tb_para['wanem1-eth2'], self.tb_para['TG3_DPIP']],[self.tb_para['wanem2-eth2'], self.tb_para['TG4_DPIP']]]
        # self.outin = [["pass-through", "pass-through"],["pass-through", "pass-through"]]
        self.tgdpIPs = [[self.tb_para['wanem1-eth2'], self.tb_para['TG3_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]

    def cycle(self, tgdpIP, wid):
        self.expectedFlows = 1
        self.startFlowsTestingLocal(False, wid)
        self.setWanFirewall(2)
        self.expectedFlows = 0
        self.verifyFlows(tgdpIP, True, wanemId=wid)
        self.setWanFirewall(0)

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.cycle(self.tgdpIPs[0], 0)    # wanem1 -> tgb1
        self.tgdpIPs = [[self.tb_para['wanem2-eth2'], self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)    # wanem2 -> tgb2
        self.after()

    def test_StatefullFirewallDualIlrmW2LptSFWLocalExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
