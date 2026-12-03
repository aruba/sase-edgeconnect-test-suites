import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_L2Wpt_SFW_Harden
]
class TestStatefulFirewallDualIlrmL2WptSFWHarden(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30701:Dual ILRM,L2W passthrough, SFW-> allow, hardened -> drop
    author: xtu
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
        # So in this case we don't verify the traffic send from tgb2 to tga2
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG1_DPIP']], [self.tb_para['TG4_DPIP'], self.tb_para['TG2_DPIP']]]
        self.outin = [["pass-through", "pass-through"], ["pass-through", "None"]]

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.setWanFirewall(2)  # Stateful
        self.startFlowsTesting()
        self.setWanFirewall(1)  # Harden
        self.outin = [["pass-through", "None"], ["pass-through", "None"]]
        self.startFlowsTesting()
        self.after()

    def test_StatefullFirewallDualIlrmL2WptSFWHarden(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
