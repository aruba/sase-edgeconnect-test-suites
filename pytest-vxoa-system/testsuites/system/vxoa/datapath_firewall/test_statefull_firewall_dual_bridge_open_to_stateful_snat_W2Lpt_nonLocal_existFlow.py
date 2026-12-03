import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_Open_To_Stateful_SNAT_W2Lpt_nonLocal_existFlow
]
class TestStatefulFirewallDualBridgeOpenToStatefulSNATW2LptNonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31846: Dual bridge, change the mode from open to stateful+snat and check the W2L traffic, passthrough, non local, flow exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG5", "TG1", "TG6", "TG2"])
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]

    def cycle(self, tgdpIP):
        self.expectedFlows = 1
        self.startFlowsTesting(False)
        self.setWanFirewall(3)
        self.expectedFlows = 0
        self.verifyFlows(tgdpIP)
        self.setWanFirewall(0)

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.cycle(self.tgdpIPs[0])    # tgc1 -> tga1
        self.tgdpIPs = [[self.tb_para['TG6_DPIP'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tgc2 -> tga2
        self.after()

    def test_StatefullFirewallDualBridgeOpenToStatefulSNATW2LptNonLocalExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
