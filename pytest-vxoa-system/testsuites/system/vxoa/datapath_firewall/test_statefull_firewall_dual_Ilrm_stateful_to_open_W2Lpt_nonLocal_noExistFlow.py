import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_stateful_to_open_W2Lpt_nonLocal_noExistFlow
]
class TestStatefulFirewallDualIlrmStatefulToOpenW2LptNonLocalNoExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31190: Dual ILRM, change mode from stateful to openand check the W2L traffic, passthrough, non local, flow doesn't exist -> allow
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']], [self.tb_para['TG2_DPIP'], self.tb_para['TG4_DPIP']]]
        self.outin = [["pass-through", "pass-through"], ["pass-through", "pass-through"]]
    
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
        
    def test_StatefullFirewallDualIlrmStatefulToOpenW2LptNonLocalNoExistFlow(self):
        self.before()
        self.setWanFirewall(2)  # Stateful
        self.setWanFirewall(0)  # Open
        self.startFlowsTesting()
