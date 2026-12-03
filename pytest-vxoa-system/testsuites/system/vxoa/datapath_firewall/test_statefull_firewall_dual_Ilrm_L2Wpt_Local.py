import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_ilrm_L2Wpt_Local
]
class TestStatefulFirewallDualIlrmL2WptLocal(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30663:Dual ILRM,L2W passthrough, local traffic -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'B'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualIlrm'
        self.tgs_info = createSpecificTgInfos(["TG3", "TG4"])
        # tgb1 - (lan0)ECVB(wan0) - (eth2)wanem1
        # tgb2 - (lan1)ECVB(wan1) - (eth2)wanem2
        # When we send traffic from tgb2 to wanem2, all traffic go out from wan0 instead of wan1.
        # So in this case we don't verify the traffic send from tgb2 to wanem2

    def test_StatefullFirewallDualIlrmL2WptLocal(self):
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['wanem1-eth2']]]
        self.outin = [["pass-through", "pass-through"]]
        self.startFlowsTestingLocal(wanemId=0)
        self.tgdpIPs = [[self.tb_para['TG4_DPIP'], self.tb_para['wanem2-eth2']]]
        self.startFlowsTestingLocal(wanemId=1)
