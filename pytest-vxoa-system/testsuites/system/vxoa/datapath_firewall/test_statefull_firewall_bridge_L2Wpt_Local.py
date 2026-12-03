import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_bridge_mini_reg,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_bridge_L2Wpt_Local
]
class TestStatefulFirewallBridgeL2WptLocal(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-30912: Bridge,L2W passthrough, local traffic -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None
    
    def init(self):
        self.spApplianceMode='bridge'
        self.tgs_info = createSpecificTgInfos(["TG1"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['wanem1-eth1']]]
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

    def test_StatefullFirewallBridgeL2WptLocal(self):
        self.startFlowsTestingLocal()
