import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_Open_To_Stateful_SNAT_L2Wpt_Local_noExistFlow
]
class TestStatefulFirewallDualBridgeOpenToStatefulSNATL2WptLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31845: Dual bridge, change the mode from open to stateful+snat and check the L2W traffic, passthrough, local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['wanem1-eth1']],[self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth1']]]
        self.nat_ip = [self.tb_para['SP1_APPIP'], self.tb_para['SP4_APPIP']]
    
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
        
    def cycle(self, natIP, tgdpIP, wanemId):
        self.expectedTCPFlows = 1
        self.setWanFirewall(3) # SNAT + Stateful
        self.verifySNAT = True
        self.startFlowsTestingLocal(False, wanemId)
        self.verifyTcpDumpOnServerSide(self.wanemsessions[wanemId], natIP)
        self.verifyFlows(tgdpIP, False)
        self.setWanFirewall(0) # Open
        self.verifySNAT = False
        self.expectedTCPFlows = 0 # Bug VXOA-31249, nated tcp flow will be reset from server side.
        self.verifyTcpDumpOnServerSide(self.wanemsessions[wanemId], tgdpIP[0])
        self.verifyFlows(tgdpIP, True)

    def test_StatefullFirewallDualBridgeOpenToStatefulSNATL2WptLocalNoExistFlow(self):
        self.before()
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['wanem1-eth1']]]
        self.outin = [[self.pt_tunnels[0], self.pt_tunnels[0]]]
        self.nat_ip = [self.tb_para['SP1_APPIP']]
        self.cycle(self.nat_ip[0], self.tgdpIPs[0], 0)
        self.tgdpIPs = [[self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth1']]]
        self.outin = [[self.pt_tunnels[1], self.pt_tunnels[1]]]
        self.nat_ip = [self.tb_para['SP4_APPIP']]
        self.cycle(self.nat_ip[0], self.tgdpIPs[0], 1)
