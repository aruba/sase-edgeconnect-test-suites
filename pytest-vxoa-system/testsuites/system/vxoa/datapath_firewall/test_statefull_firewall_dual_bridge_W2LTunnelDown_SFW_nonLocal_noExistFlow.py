import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_W2LTunnelDown_SFW_nonLocal_noExistFlow
]
class TestStatefulFirewallDualBridgeW2LTunnelDownSFWnonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31087: Dual Bridge,W2L tunnel down, SFW, non local traffic, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'B'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG2", "TG4", "TG1", "TG3"])
        self.wanIPs = [[self.tb_para['SP1_APPIP'],self.tb_para['SP2_APPIP']], [self.tb_para['SP4_APPIP'],self.tb_para['SP5_APPIP']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'],self.tb_para['TG1_DPIP']], [self.tb_para['TG4_DPIP'],self.tb_para['TG2_DPIP']]]
        self.createTunnel = True
        self.expectedFlows = 0
    
    def __adminDownTunnels(self):
        for tunnels in self.tunnels:
            self.step.genStep("Admin down tunnel %s." % tunnels[0])
            self.spsessions[0].execute("interface tunnel %s admin down" % tunnels[0])
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
    
    def test_StatefullFirewallDualBridgeW2LTunnelDownSFWnonLocalNoExistFlow(self):
        self.__adminDownTunnels()
        self.setWanFirewall(2)
        self.startFlowsTesting()
        
