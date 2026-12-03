import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_W2Lpt_SFW_nonLocal_existFlow
]
class TestStatefulFirewallDualIlrmW2LptSFWnonLocalExistFlow(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30703:Dual ILRM,W2L passthrough, non-local traffic, SFW, flow exist -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = 'A'

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG3", "TG2", "TG4"])
        #self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']],[self.tb_para['TG2_DPIP'],self.tb_para['TG4_DPIP']]]
        #self.outin = [["pass-through", "pass-through"],["pass-through", "pass-through"]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG3_DPIP']]]
        self.outin = [["pass-through", "pass-through"]]
    
    def before(self):
        if self.beyond819:
            self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
            self.spsessions[1].execute("subnet %s/32 nexthop %s interface bvi1" % (self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth1']))
        elif self.beyond817:
            self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
            self.spsessions[1].execute("subnet %s/32 nexthop %s" % (self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth1']))
        else:
            self.spsessions[0].execute("ip datapath route %s /32 %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))

    def restore(self):
        if self.beyond819:
            self.spsessions[0].execute("no subnet %s/32 nexthop %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
            self.spsessions[1].execute("no subnet %s/32 nexthop %s interface bvi1" % (self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth1']))
        elif self.beyond817:
            self.spsessions[0].execute("no subnet %s/32 nexthop %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))
            self.spsessions[1].execute("no subnet %s/32 nexthop %s" % (self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth1']))
        else:
            self.spsessions[0].execute("no ip datapath route %s /32 %s" % (self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth2']))

    def cycle(self, tgdpIP):
        self.expectedFlows = 1
        if self.beyond819:
            json_data = {"type": "route", "ipAddress": self.tgdpIPs[0][0], "inPort": "l2w", "overlayId": "0"}
            ret = appliancePostBySp("routes/preferredRoute", json_data, self.sps[0])
            self.step.genInfo("Query result: %s" % ret)
        self.startFlowsTesting(False)
        self.setWanFirewall(2)
        self.expectedFlows = 0
        self.abortFlows()
        self.verifyFlows(tgdpIP)
        self.setWanFirewall(0)

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.cycle(self.tgdpIPs[0])    # tga1 -> tgb1
        self.tgdpIPs = [[self.tb_para['TG2_DPIP'], self.tb_para['TG4_DPIP']]]
        self.cycle(self.tgdpIPs[0])    # tga2 -> tgb2
        self.after()

    def test_StatefullFirewallDualIlrmW2LptSFWnonLocalExistFlow(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
