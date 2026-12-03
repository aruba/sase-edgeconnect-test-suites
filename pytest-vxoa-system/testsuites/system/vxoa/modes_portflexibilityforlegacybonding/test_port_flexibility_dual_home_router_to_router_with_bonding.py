import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualHomeRouterToRouterWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualHomeRouterToRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3280:Change from Dual Home Router to Router with Bonding
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'router'
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True

    def getOrigModeConfig(self):
        return ['system bonding disable', 'no system router rtr1'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - dual home router.")
        ip1 = self.tb_para["SP4_APPIP"]
        nh1 = self.tb_para["WANEM_DPIP6"]
        ip2 = self.tb_para["SP6_APPIP"]
        nh2 = self.tb_para["WANEM_DPIP7"]
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1, nh1, ip2, nh2))
        self.spsessions[0].execute("write memory")
        info = getSystemInfo(self.spsessions[0])
        assert_equal(info['System Mode'], 'router')

    def switchMode(self):
        self.step.genStep("Switch appliance from dual home router to router with bonding mode.")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s1" % (self.tgs[0]['app_ip'], re.findall(r'.*\.', self.tgs[0]['app_ip'])[0]))
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityDualHomeRouterToRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
