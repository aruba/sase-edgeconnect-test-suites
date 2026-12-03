import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_ilrm_W2Lpt_SFW_nonLocal_existFlow
]
class TestStatefulFirewallIlrmW2LptSFWnonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30907:ILRM,W2L passthrough, non-local traffic, SFW, flow exist -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='ilrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]

    def switchMode(self):
        self.step.genStep("Switch appliance from dual inline router to inline-router mode.")
        for interface in ['lan1', 'wan1']:
            router = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and interface in x][0].split()[2]
            self.spsessions[0].execute('no system router %s' % router)
        self.spsessions[0].execute("write memory")

    def restore(self):
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
        self.step.genInfo("Verify EVCB is restored to dual inline router mode.")
        assert_true("wan1" in self.spsessions[0].execute("show system"))

    def cycle(self, tgdpIP):
        self.expectedFlows = 1
        self.startFlowsTesting(False)
        self.setWanFirewall(2)
        self.expectedFlows = 0
        self.verifyFlows(tgdpIP)
        self.setWanFirewall(0)

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.cycle(self.tgdpIPs[0])    # tga1 -> tgb1
        self.after()

    def test_StatefullFirewallIlrmW2LptSFWnonLocalExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
