import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_W2Lpt_SFW_Local_noExistFlow
]
class TestStatefulFirewallDualIlrmW2LptSFWLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30747:Dual ILRM,W2L passthrough, local traffic, SFW, flow doesn't exist -> drop
    author: xtu
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG4"])
        self.tgdpIPs = [[self.tb_para['wanem1-eth2'], self.tb_para['TG3_DPIP']],[self.tb_para['wanem2-eth2'],self.tb_para['TG4_DPIP']]]
        self.expectedFlows = 0

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(2)
        self.startFlowsTestingLocal()
        self.after()

    def test_StatefullFirewallDualIlrmW2LptSFWLocalNoExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
