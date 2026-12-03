import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_Open_To_Stateful_SNAT_W2Ltunnel_nonLocal_noExistFlow
]
class TestStatefulFirewallDualIlrmOpenToStatefulSNATW2LtunnelNonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31950: Dual ILRM, change mode from open to stateful+snat and check the W2L traffic, tunnel, non local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']],[self.tb_para['TG2_DPIP'],self.tb_para['TG4_DPIP']]]
        self.wanIPs = [[self.tb_para['SP2_APPIP'], self.tb_para['SP1_APPIP']],[self.tb_para['SP5_APPIP'],self.tb_para['SP4_APPIP']]]
        self.createTunnel = True
    
    def before(self):
        self.outin = [[self.tunnels[0][0],self.tunnels[0][0]],[self.tunnels[1][0],self.tunnels[1][0]]]
    
    def setRoutePolicy(self):
        # tgb1 - (lan0)ECVB(wan0) - (eth2)wanem1(eth1) - (wan0)ECVA(lan0) - tga1
        # tgb2 - (lan1)ECVB(wan1) - (eth2)wanem2(eth1) - (wan1)ECVA(lan1) - tga2
        # When we send traffic from tgb2 to tga2, all traffic go to tunnel between wan0 instead of wan1, which work as design.
        # So in this case we need to set route policy when traffic send from tgb2 to tga2 let it goes to tunnel between wan1.
        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgdpIPs[1][0], self.tgdpIPs[1][1]))
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnels[1][0])
    
    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(3)
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallDualIlrmOpenToStatefulSNATW2LtunnelNonLocalNoExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
