import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_W2Lpt_SFW_Local_existFlow
]
class TestStatefulFirewallDualBridgeW2LptSFWLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30825:Dual Bridge,W2L passthrough, local traffic, SFW, flow exist -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])
        #self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']],[self.tb_para['wanem2-eth1'], self.tb_para['TG2_DPIP']]]
        # self.outin = [["pass-through", "pass-through"],["pass-through", "pass-through"]]
        self.tgdpIPs = [[self.tb_para['wanem1-eth1'], self.tb_para['TG1_DPIP']]]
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
        self.cycle(self.tgdpIPs[0], 0)    # wanem1 -> tga1
        self.tgdpIPs = [[self.tb_para['wanem2-eth1'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0], 1)    # wanem2 -> tga2
        self.after()

    def test_StatefullFirewallDualBridgeW2LptSFWLocalExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
