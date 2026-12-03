import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_Open_To_Stateful_SNAT_L2Wpt_Local_noExistFlow
]
class TestStatefulFirewallDualIlrmOpenToStatefulSNATL2WptLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31837: Dual ILRM, change the mode from open to stateful+snat and check the L2W traffic, passthrough, local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG4"])
        # tgb1 - (lan0)ECVB(wan0) - (eth2)wanem1
        # tgb2 - (lan1)ECVB(wan1) - (eth2)wanem2
        self.nat_ip = [self.tb_para['SP2_APPIP'], self.tb_para['SP5_APPIP']]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['wanem1-eth2']], [self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth2']]]
    
    def before(self):
        self.pt_tunnels = []
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        for i,ip in enumerate(self.nat_ip):
            tunnel = "pt_tunnel%s" % (i+1)
            self.spsessions[0].execute("interface tunnel %s create %s 0.0.0.0 32 auto no_encap" % (tunnel, ip))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel)
            self.pt_tunnels.append(tunnel)
        
    def cycle(self, natIP, tgdpIP, wanemId):
        self.expectedTCPFlows = 1
        self.setWanFirewall(3) # SNAT + Stateful
        self.verifySNAT = True
        self.startFlowsTestingLocal(False, wanemId)
        self.verifyTcpDumpOnServerSide(self.wanemsessions[wanemId], natIP, 'eth2')
        self.verifyFlows(tgdpIP, False)
        self.setWanFirewall(0) # Open
        self.verifySNAT = False
        self.expectedTCPFlows = 0 # Bug VXOA-31249, nated tcp flow will be reset from server side.
        self.verifyTcpDumpOnServerSide(self.wanemsessions[wanemId], tgdpIP[0], 'eth2')
        self.verifyFlows(tgdpIP, True)
    
    def addRoutePolicy(self, pt_tunnel):
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s" % pt_tunnel)
        
    def test_StatefullFirewallDualIlrmOpenToStatefulSNATL2WptLocalNoExistFlow(self):
        self.before()
        self.addRoutePolicy(self.pt_tunnels[0])
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['wanem1-eth2']]]
        self.outin = [[self.pt_tunnels[0], self.pt_tunnels[0]]]
        self.nat_ip = [self.tb_para['SP2_APPIP']]
        self.cycle(self.nat_ip[0], self.tgdpIPs[0], 0)
        
        self.addRoutePolicy(self.pt_tunnels[1])
        self.tgdpIPs = [[self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth2']]]
        self.outin = [[self.pt_tunnels[1], self.pt_tunnels[1]]]
        self.nat_ip = [self.tb_para['SP5_APPIP']]
        self.cycle(self.nat_ip[0], self.tgdpIPs[0], 1)
