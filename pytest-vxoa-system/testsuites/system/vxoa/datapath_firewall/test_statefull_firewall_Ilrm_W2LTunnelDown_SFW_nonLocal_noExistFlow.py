import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_ilrm_W2LTunnelDown_SFW_nonLocal_noExistFlow
]
class TestStatefulFirewallIlrmW2LTunnelDownSFWnonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31947: ILRM,W2L tunnel down, SFW, non local traffic, flow doesn't exist -> drop
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='ilrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3"])
        self.wanIPs = [[self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']]]
        self.createTunnel = True
        self.expectedFlows = 0
    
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
    
    def __adminDownTunnels(self):
        for tunnels in self.tunnels:
            self.step.genStep("Admin down tunnel %s." % tunnels[0])
            self.spsessions[0].execute("interface tunnel %s admin down" % tunnels[0])
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
    
    def test_StatefullFirewallIlrmW2LTunnelDownSFWnonLocalNoExistFlow(self):
        self.__adminDownTunnels()
        self.setWanFirewall(2)
        self.startFlowsTesting()
        
