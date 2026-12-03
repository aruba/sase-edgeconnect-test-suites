import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_Open_To_Stateful_SNAT_W2Lpt_Local_noExistFlow
]
class TestStatefulFirewallDualIlrmOpenToStatefulSNATW2LptLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31841: Dual ILRM, change the mode from open to stateful+snat and check the W2L traffic, passthrough, local, flow doesn't exist -> drop
    author: yizhang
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
        self.setWanFirewall(3)
        self.startFlowsTestingLocal()
        self.after()

    def test_StatefullFirewallDualIlrmOpenToStatefulSNATW2LptLocalNoExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
