import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_bridge_mini_reg,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_L2Wpt_SFW_Harden
]
class TestStatefulFirewallDualBridgeL2WptSFWHarden(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30787:Dual Bridge,L2W passthrough, SFW-> allow, hardened -> drop
    author: xtu
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = 'C'

    def before(self):
        if self.beyond817:
            self.spsessions[0].execute("subnet %s/32 nexthop %s interface bvi1" % (self.tb_para['TG6_DPIP'], self.tb_para['wanem2-eth1']))

    def restore(self):
        if self.beyond817:
            self.spsessions[0].execute("no subnet %s/32 nexthop %s interface bvi1" % (self.tb_para['TG6_DPIP'], self.tb_para['wanem2-eth1']))

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG5", "TG2", "TG6"])
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG5_DPIP']], [self.tb_para['TG2_DPIP'], self.tb_para['TG6_DPIP']]]
        self.outin = [["pass-through", "pass-through"], ["pass-through", "pass-through"]]

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.setWanFirewall(1)  # Harden
        self.outin = [["pass-through", "None"], ["pass-through", "None"]]
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallDualBridgeL2WptSFWHarden(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
