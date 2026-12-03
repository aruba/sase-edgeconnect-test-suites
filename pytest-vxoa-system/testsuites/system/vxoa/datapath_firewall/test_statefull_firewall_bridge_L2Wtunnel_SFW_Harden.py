import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_bridge_L2Wtunnel_SFW_Harden,
    pytest.mark.skip()
]
class TestStatefulFirewallBridgeL2WtunnelSFWHarden(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-30920: Bridge,L2W tunnel, SFW or hardened -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='bridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG5"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG5_DPIP']]]
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['SP3_APPIP']]]
        self.outin = [[]]
        self.createTunnel = True
    
    def switchMode(self):
        self.step.genStep("Switch appliance EVCA from Dual Bridge to (Single) Bridge mode.")
        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.step.genInfo("Wait for appliance to come up after reboot for 180 seconds.")
        time.sleep(180)  # wait for appliance to come up
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genInfo("Verify EVCA is changed to single bridge mode.")
        assert_true("bvi1" not in self.spsessions[0].execute("show system"))
    
    def restore(self):
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if 'interface bvi1' in x]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
        self.reboot_required = True
        self.step.genInfo("Verify EVCA is restored to dual bridge mode.")
        assert_true("bvi1" in self.spsessions[0].execute("show system"))
    
    def setRoutePolicy(self):
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s" % self.tunnels[0][0])
    
    def test_StatefullFirewallBridgeL2WtunnelSFWHarden(self):
        self.outin = [[self.tunnels[0][0], self.tunnels[0][0]]]
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.setWanFirewall(1)  # Harden
        self.startFlowsTesting()
