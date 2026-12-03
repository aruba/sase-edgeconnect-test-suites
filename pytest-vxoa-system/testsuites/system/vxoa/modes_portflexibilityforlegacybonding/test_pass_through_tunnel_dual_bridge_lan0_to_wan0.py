import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_1,
    pytest.mark.TestPortFlexibilityPassThroughTunnelDualBridgeLan0ToWan0,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelDualBridgeLan0ToWan0(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3739:Dual Bridge Mode - Lan0 (Lan-If) to Wan0 (WAN-If)
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tgc", "tgd"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP3_APPIP'], self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x]

    def test_PortFlexibilityPassThroughTunnelDualBridgeLan0ToWan0(self):
        self.systemVxoaPassThroughTunnelTemp()
