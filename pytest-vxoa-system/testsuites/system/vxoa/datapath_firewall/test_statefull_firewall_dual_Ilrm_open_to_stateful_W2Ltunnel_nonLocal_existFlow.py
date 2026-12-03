import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_ILRM_mini_reg,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_open_to_stateful_W2Ltunnel_nonLocal_existFlow
]
class TestStatefulFirewallDualIlrmOpenToStatefulW2LtunnelNonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31195: Dual ILRM, change mode from open to stateful and check the W2L traffic, tunnel, non local, flow exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        self.wanIPs = [[self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']],[self.tb_para['SP5_APPIP'],self.tb_para['SP4_APPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']],[self.tb_para['TG2_DPIP'],self.tb_para['TG4_DPIP']]]
        self.createTunnel = True
    
    def setRoutePolicy(self):
        # tgb1 - (lan0)ECVB(wan0) - (eth2)wanem1(eth1) - (wan0)ECVA(lan0) - tga1
        # tgb2 - (lan1)ECVB(wan1) - (eth2)wanem2(eth1) - (wan1)ECVA(lan1) - tga2
        # When we send traffic from tgb2 to tga2, all traffic go to tunnel between wan0 instead of wan1, which work as design.
        # So in this case we need to set route policy when traffic send from tgb2 to tga2 let it goes to tunnel between wan1.
        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgdpIPs[1][0], self.tgdpIPs[1][1]))
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnels[1][0])
    
    def cycle(self, tgdpIP):
        self.expectedTCPFlows = 1
        self.startFlowsTesting(False)
        self.setWanFirewall(0)  # Open
        self.expectedTCPFlows = 0
        self.verifyFlows(tgdpIP, False)
        self.setWanFirewall(2)  # Stateful
        self.verifyFlows(tgdpIP, True)
        
    def test_StatefullFirewallDualIlrmOpenToStatefulW2LtunnelNonLocalExistFlow(self):
        self.outin = [[self.tunnels[0][0],self.tunnels[0][0]]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']]]
        self.cycle(self.tgdpIPs[0])
        self.outin = [[self.tunnels[1][0],self.tunnels[1][0]]]
        self.tgdpIPs = [[self.tb_para['TG2_DPIP'],self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0])
