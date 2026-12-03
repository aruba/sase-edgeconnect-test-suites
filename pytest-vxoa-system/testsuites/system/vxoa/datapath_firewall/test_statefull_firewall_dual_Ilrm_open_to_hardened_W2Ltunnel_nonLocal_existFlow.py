import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_open_to_hardened_W2Ltunnel_nonLocal_existFlow
]
class TestStatefulFirewallDualIlrmOpenToHardenedW2LtunnelNonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31128: Dual ILRM, change the mode from open to hardened and check the W2L traffic, tunnel, non local, flow exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        self.wanIPs = [[self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']],[self.tb_para['SP5_APPIP'],self.tb_para['SP4_APPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']],[self.tb_para['TG2_DPIP'], self.tb_para['TG4_DPIP']]]
        self.createTunnel = True

    def setRoutePolicy(self):
        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgdpIPs[0][0], self.tgdpIPs[0][1]))
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnels[0][0])
        self.spsessions[0].execute("route-map map1 20 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgdpIPs[1][0], self.tgdpIPs[1][1]))
        self.spsessions[0].execute("route-map map1 20 set tunnel %s if-down pass-through" % self.tunnels[1][0])
    
    def cycle(self, tgdpIP):
        self.expectedTCPFlows = 1
        self.startFlowsTesting(False)
        self.setWanFirewall(1)
        self.expectedTCPFlows = 0
        self.verifyFlows(tgdpIP)
        self.setWanFirewall(0)

    def test_StatefullFirewallDualIlrmOpenToHardenedW2LtunnelNonLocalExistFlow(self):
        self.outin = [[self.tunnels[0][0],self.tunnels[0][0]]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tga1 -> tgb1
        self.outin = [[self.tunnels[1][0],self.tunnels[1][0]]]
        self.tgdpIPs = [[self.tb_para['TG2_DPIP'], self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tga2 -> tgb2
