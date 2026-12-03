import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityDualBridgeToRouterWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualBridgeToRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3288:Change from Dual Bridge to Router with Bonding
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'

    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG7_DPIP'], self.tgs[1]['datapath_ip']]]
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Bridge to Router mode with Bonding.")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s1" % (self.wanIPs[0][0], re.findall(r'.*\.', self.wanIPs[0][0])[0]))
        self.spsessions[0].execute("system mode router wan0 inbound-max-bw 0")
        self.spsessions[0].execute("system mode router wan0 inbound-max-bw 0")
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityDualBridgeToRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
