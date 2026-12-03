import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_bridge_mini_reg,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_bridge_W2LTunnelDown_SFW_nonLocal_noExistFlow
]
class TestStatefulFirewallBridgeW2LTunnelDownSFWnonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31948: Bridge,W2L tunnel down, SFW, non local traffic, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'B'

    def init(self):
        self.spApplianceMode='bridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3"])
        self.wanIPs = [[self.tb_para['SP1_APPIP'],self.tb_para['SP2_APPIP']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'],self.tb_para['TG1_DPIP']]]
        self.createTunnel = True
        self.expectedFlows = 0
    
    def switchMode(self):
        self.step.genStep("Switch appliance EVCA from Dual Bridge to (Single) Bridge mode.")
        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genInfo("Verify EVCA is changed to single bridge mode.")
        assert_true("bvi1" not in self.spsessions[0].execute("show system"))
    
    def restore(self):
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if 'interface bvi1' in x]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
        self.reboot_required = True
        self.step.genInfo("Verify EVCA is restored to dual bridge mode.")
        assert_true("bvi1" in self.spsessions[0].execute("show system"))
    
    def __adminDownTunnels(self):
        for tunnels in self.tunnels:
            self.step.genStep("Admin down tunnel %s." % tunnels[0])
            self.spsessions[0].execute("interface tunnel %s admin down" % tunnels[0])
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
    
    def test_StatefullFirewallBridgeW2LTunnelDownSFWnonLocalNoExistFlow(self):
        self.__adminDownTunnels()
        self.setWanFirewall(2)
        self.startFlowsTesting()
        
