import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_L2WtunnelSFWHarden,
    pytest.mark.skip()
]
class TestStatefulFirewallDualBridgeL2WtunnelSFWHarden(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30788:Dual Bridge,L2W tunnel, SFW or hardened -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG5", "TG2", "TG6"])
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['SP3_APPIP']],[self.tb_para['SP4_APPIP'],self.tb_para['SP6_APPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG5_DPIP']],[self.tb_para['TG2_DPIP'],self.tb_para['TG6_DPIP']]]
        self.outin = [[]]
        self.createTunnel = True

    def before(self):
        self.outin = [[self.tunnels[0][0],self.tunnels[0][0]],[self.tunnels[1][0],self.tunnels[1][0]]]
    
    def setRoutePolicy(self):
        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgdpIPs[0][0], self.tgdpIPs[0][1]))
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnels[0][0])
        self.spsessions[0].execute("route-map map1 20 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgdpIPs[1][0], self.tgdpIPs[1][1]))
        self.spsessions[0].execute("route-map map1 20 set tunnel %s if-down pass-through" % self.tunnels[1][0])

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.setWanFirewall(1)  # Harden
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallDualBridgeL2WtunnelSFWHarden(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
