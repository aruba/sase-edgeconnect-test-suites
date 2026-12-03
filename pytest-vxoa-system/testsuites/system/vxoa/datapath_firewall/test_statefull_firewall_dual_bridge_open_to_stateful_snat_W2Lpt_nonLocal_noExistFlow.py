import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_Open_To_Stateful_SNAT_W2Lpt_nonLocal_noExistFlow
]
class TestStatefulFirewallDualBridgeOpenToStatefulSNATW2LptNonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31847: Dual bridge, change the mode from open to stateful+snat and check the W2L traffic, passthrough, non local, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG5", "TG1", "TG6", "TG3"])
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']],[self.tb_para['TG6_DPIP'],self.tb_para['TG3_DPIP']]]
        self.expectedFlows = 0

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(3)
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallDualBridgeOpenToStatefulSNATW2LptNonLocalNoExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
