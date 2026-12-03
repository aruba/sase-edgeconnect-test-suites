import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualHomeRouterToRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualHomeRouterToRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3279:Change from Dual Home Router to Router
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'router'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG8_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return ['no system router rtr1'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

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
        self.step.genStep("Switch appliance from dual home router to router mode.")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s1" % (self.wanIPs[0][0], re.findall(r'.*\.', self.wanIPs[0][0])[0]))
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityDualHomeRouterToRouter(self):
        self.systemVxoaPortFlexibilityTemp()
