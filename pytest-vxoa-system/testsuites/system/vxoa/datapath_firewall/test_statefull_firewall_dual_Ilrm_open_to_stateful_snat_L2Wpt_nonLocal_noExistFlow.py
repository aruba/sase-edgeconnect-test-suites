import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_Open_To_Stateful_SNAT_L2Wpt_nonLocal_noExistFlow
]
class TestStatefulFirewallDualIlrmOpenToStatefulSNATL2WptNonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31835: Dual ILRM, change the mode from open to stateful+snat and check the L2W traffic, passthrough, non local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG1", "TG4", "TG2"])
        # tgb1 - (lan0)ECVB(wan0) - (eth2)wanem1(eth1) - (wan0)ECVA(lan0) - tga1
        # tgb2 - (lan1)ECVB(wan1) - (eth2)wanem2(eth1) - (wan1)ECVA(lan1) - tga2
        # When we send traffic from tgb2 to tga2, all traffic go out from wan0 instead of wan1, which work as design.
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG1_DPIP']],[self.tb_para['TG4_DPIP'], self.tb_para['TG2_DPIP']]]
        self.nat_ip = [self.tb_para['SP2_APPIP'], self.tb_para['SP5_APPIP']]
    
    def before(self):
        self.pt_tunnels = []
        pri = 0
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        for i,ip in enumerate(self.nat_ip):
            tunnel = "pt_tunnel%s" % (i+1)
            self.spsessions[0].execute("interface tunnel %s create %s 0.0.0.0 32 auto no_encap" % (tunnel, ip))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel)
            pri+=1
            self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (pri, self.tgdpIPs[i][0], self.tgdpIPs[i][1]))
            self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (pri, tunnel))
            pri+=1
            self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (pri, self.tgdpIPs[i][1], self.tgdpIPs[i][0]))
            self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (pri, tunnel))
            self.pt_tunnels.append(tunnel)
        
    def cycle(self, natIP, tgdpIP):
        self.expectedTCPFlows = 1
        self.setWanFirewall(3) # SNAT + Stateful
        self.verifySNAT = True
        self.startFlowsTesting(False)
        self.verifyTcpDumpOnServerSide(self.tgs[1]['tgsess'], natIP)
        self.verifyFlows(tgdpIP, False)
        self.setWanFirewall(0) # Open
        self.verifySNAT = False
        self.expectedTCPFlows = 0 # Bug VXOA-31249, nated tcp flow will be reset from server side.
        self.verifyTcpDumpOnServerSide(self.tgs[1]['tgsess'], tgdpIP[0])
        self.verifyFlows(tgdpIP, True)
        
    def test_StatefullFirewallDualIlrmOpenToStatefulSNATL2WptNonLocalNoExistFlow(self):
        self.before()
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG1_DPIP']]]
        self.outin = [[self.pt_tunnels[0], self.pt_tunnels[0]]]
        self.nat_ip = [self.tb_para['SP2_APPIP']]
        self.cycle(self.nat_ip[0], self.tgdpIPs[0])
        self.tgdpIPs = [[self.tb_para['TG4_DPIP'], self.tb_para['TG2_DPIP']]]
        self.outin = [[self.pt_tunnels[1], self.pt_tunnels[1]]]
        self.nat_ip = [self.tb_para['SP5_APPIP']]
        self.cycle(self.nat_ip[0], self.tgdpIPs[0])
