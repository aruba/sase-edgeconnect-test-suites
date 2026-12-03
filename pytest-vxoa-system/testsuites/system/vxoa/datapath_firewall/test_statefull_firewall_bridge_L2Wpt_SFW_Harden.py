import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_bridge_mini_reg,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_bridge_L2Wpt_SFW_Harden
]
class TestStatefulFirewallBridgeL2WptSFWHarden(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-30915: Bridge,L2W passthrough, SFW-> allow, hardened -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'
    
    def init(self):
        self.spApplianceMode='bridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG5"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG5_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]
    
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

    def test_StatefullFirewallBridgeL2WptSFWHarden(self):
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.outin = [["pass-through", "None"]]
        self.setWanFirewall(1)  # Harden
        self.startFlowsTesting()
