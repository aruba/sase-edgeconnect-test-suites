import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_L2Wpt_nonLocal
]
class TestStatefulFirewallDualIlrmL2WptNonLocal(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30634:Dual ILRM,L2W passthrough, non-local traffic -> allow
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
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG1_DPIP']],[self.tb_para['TG4_DPIP'], self.tb_para['TG2_DPIP']]]
        self.outin = [["pass-through", "pass-through"],["pass-through", "None"]]

    def test_StatefullFirewallDualIlrmL2WptNonLocal(self):
        self.systemVxoaStatefullFirewallBridgeIlrmTemp()
