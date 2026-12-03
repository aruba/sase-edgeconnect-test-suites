import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_Open_To_Stateful_SNAT_W2Lpt_nonLocal_noExistFlow
]
class TestStatefulFirewallDualIlrmOpenToStatefulSNATW2LptNonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31839: Dual ILRM, change the mode from open to stateful+snat and check the W2L traffic, passthrough, non local, flow doesn't exist-> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']],[self.tb_para['TG2_DPIP'],self.tb_para['TG4_DPIP']]]
        self.expectedFlows = 0

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(3)
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallDualIlrmOpenToStatefulSNATW2LptNonLocalNoExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
