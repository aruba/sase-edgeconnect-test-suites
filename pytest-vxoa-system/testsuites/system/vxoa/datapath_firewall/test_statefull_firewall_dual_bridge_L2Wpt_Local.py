import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_L2Wpt_Local
]
class TestStatefulFirewallDualBridgeL2WptLocal(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    vxoa-30785:Dual Bridge,L2W passthrough, local traffic -> allow
    author: xtu
    """
    def init_sps(self):
        self.spa = 'A'
        self.spb = None

    def init(self):
        self.spApplianceMode='dualBridge'
        self.tgs_info = createSpecificTgInfos(["TG1", "TG2"])

    def test_StatefullFirewallDualBridgeL2WptLocal(self):
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['wanem1-eth1']]]
        self.outin = [["pass-through", "pass-through"]]
        self.startFlowsTestingLocal(wanemId=0)
        self.tgdpIPs = [[self.tb_para['TG2_DPIP'], self.tb_para['wanem2-eth1']]]
        self.startFlowsTestingLocal(wanemId=1)
