import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_hardened_to_stateful_W2Ltunnel_nonLocal_existFlow
]
class TestStatefulFirewallDualBridgeHardenedToStatefulW2LtunnelnonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31753: Dual bridge, change mode from hardened to stateful and check the W2L traffic, tunnel, non local, flow exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG5", "TG1", "TG6", "TG2"])
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['SP3_APPIP']],[self.tb_para['SP4_APPIP'],self.tb_para['SP6_APPIP']]]
        self.createTunnel = True
    
    def setRoutePolicy(self):
        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tb_para['TG1_DPIP'], self.tb_para['TG5_DPIP']))
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnels[0][0])
        self.spsessions[0].execute("route-map map1 20 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tb_para['TG2_DPIP'], self.tb_para['TG6_DPIP']))
        self.spsessions[0].execute("route-map map1 20 set tunnel %s if-down pass-through" % self.tunnels[1][0])

    def cycle(self, tgdpIP):
        self.expectedTCPFlows = 1
        self.startFlowsTesting(False)
        self.setWanFirewall(1)  # Hardened
        self.expectedTCPFlows = 0
        self.verifyFlows(tgdpIP, False)
        self.setWanFirewall(2)  # Stateful
        self.verifyFlows(tgdpIP, True)
        self.setWanFirewall(0)
        
    def test_StatefullFirewallDualBridgeHardenedToStatefulW2LtunnelnonLocalExistFlow(self):
        self.outin = [[self.tunnels[0][0],self.tunnels[0][0]]]
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tb_para['TG1_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tgc1 -> tga1
        self.outin = [[self.tunnels[1][0],self.tunnels[1][0]]]
        self.tgdpIPs = [[self.tb_para['TG6_DPIP'], self.tb_para['TG2_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tgc2 -> tga2
