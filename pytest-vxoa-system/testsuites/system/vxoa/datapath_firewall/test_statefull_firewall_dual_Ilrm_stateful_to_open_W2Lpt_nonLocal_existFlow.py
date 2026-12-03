import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_ILRM_mini_reg,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_stateful_to_open_W2Lpt_nonLocal_existFlow
]
class TestStatefulFirewallDualIlrmStatefulToOpenW2LptNonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31189: Dual ILRM, change the mode from stateful to open and check the W2L traffic, passthrough, non local, flow exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        self.outin = [["pass-through", "pass-through"]]
    
    def before(self):
        if self.beyond817:
            self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
            self.spsessions[1].execute("subnet %s/32 nexthop %s interface bvi1" % (self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth1']))
        else:
            self.spsessions[0].execute("ip datapath route %s /32 %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
    
    def restore(self):
        if self.beyond817:
            self.spsessions[0].execute("no subnet %s/32 nexthop %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
            self.spsessions[1].execute("no subnet %s/32 nexthop %s interface bvi1" % (self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth1']))
        else:
            self.spsessions[0].execute("no ip datapath route %s /32 %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
    
    def cycle(self, tgdpIP):
        self.expectedFlows = 1
        self.expectedTCPFlows = 1
        self.startFlowsTesting(False)
        self.setWanFirewall(2)  # Stateful
        self.expectedFlows = 0
        self.expectedTCPFlows = 0
        self.verifyFlows(tgdpIP, False)
        self.expectedFlows = 1
        self.expectedTCPFlows = 0
        self.setWanFirewall(0)  # Open
        self.verifyFlows(tgdpIP, True)
        
    def test_StatefullFirewallDualIlrmStatefulToOpenW2LptNonLocalExistFlow(self):
        self.before()
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']]]
        self.cycle(self.tgdpIPs[0])
        self.tgdpIPs = [[self.tb_para['TG2_DPIP'], self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0])
