import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityDualBridgeToRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualBridgeToRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3274:Change from Dual Bridge to Router.
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'

    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG7_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Bridge to Router mode.")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s1" % (self.wanIPs[0][0], re.findall(r'.*\.', self.wanIPs[0][0])[0]))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.wanIPs[0][0])
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 2000" % self.wanIPs[0][0])
        self.spsessions[0].execute("write memory")

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityDualBridgeToRouter(self):
        self.systemVxoaPortFlexibilityTemp()
