import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityBridgeToDualHomeRouterWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeToDualHomeRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3290:Change from Bridge to Dual Home Router with Bonding
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'

    def init(self):
        self.target_mode = 'router'
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge.")
        ip = self.tb_para['SP3_APPIP']
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")

    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge to Dual Home Router mode with Bonding.")
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s1 wan1 %s /24 nh %s1" % (self.tb_para['SP3_APPIP'], re.findall(r'.*\.', self.tb_para['SP3_APPIP'])[0], self.tb_para['SP5_APPIP'], re.findall(r'.*\.', self.tb_para['SP5_APPIP'])[0]))
        self.spsessions[0].execute("system mode router wan0 inbound-max-bw 0")
        self.spsessions[0].execute("system mode router wan0 outbound-max-bw 2000")
        self.spsessions[0].execute("system mode router wan1 inbound-max-bw 0")
        self.spsessions[0].execute("system mode router wan1 outbound-max-bw 2000")
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityBridgeToDualHomeRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
