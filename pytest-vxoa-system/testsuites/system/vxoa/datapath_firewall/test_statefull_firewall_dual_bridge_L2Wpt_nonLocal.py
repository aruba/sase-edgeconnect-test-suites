import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_L2Wpt_nonLocal
]
class TestStatefulFirewallDualBridgeL2WptNonLocal(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30784:Dual Bridge,L2W passthrough, non-local traffic -> allow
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
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG5_DPIP']],[self.tb_para['TG2_DPIP'], self.tb_para['TG6_DPIP']]]
        self.outin = [["pass-through", "pass-through"],["pass-through", "pass-through"]]

    def test_StatefullFirewallDualBridgeL2WptNonLocal(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
