import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_ILRM_mini_reg,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_ilrm_L2WtunnelSFWHarden
]
class TestStatefulFirewallIlrmL2WtunnelSFWHarden(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30906:ILRM,L2W tunnel, SFW or hardened -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='ilrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG1"])
        self.wanIPs = [[self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG1_DPIP']]]
        self.outin = [[]]
        self.createTunnel = True

    def before(self):
        self.outin = [[self.tunnels[0][0],self.tunnels[0][0]]]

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

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.setWanFirewall(1)  # Harden
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallIlrmL2WtunnelSFWHarden(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
