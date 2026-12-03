import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_stateful_to_open_W2Lpt_nonLocal_noExistFlow
]
class TestStatefulFirewallDualBridgeStatefulToOpenW2LptnonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31756: Dual bridge, change the mode from stateful to open and check the W2L traffic, passthrough, non local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG5", "TG1", "TG6", "TG2"])
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']], [self.tb_para['TG6_DPIP'], self.tb_para['TG2_DPIP']]]
        self.outin = [["pass-through", "pass-through"], ["pass-through", "pass-through"]]

    def test_StatefullFirewallDualBridgeStatefulToOpenW2LptnonLocalNoExistFlow(self):
        self.setWanFirewall(2)  # Stateful
        self.setWanFirewall(0)  # Open
        self.startFlowsTesting()
