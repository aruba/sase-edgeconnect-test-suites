import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualHomeRouterToInlineRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualHomeRouterToInlineRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3271:Change from Dual Home Router to Inline Router
    author: xkong
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'router-inline'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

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
        self.step.genStep("Switch appliance from dual home router to inline-router mode.")

        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0"% self.__generateLanIp(self.tb_para["TG4_DPIP"],self.tb_para["SP4_APPIP"]))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.__generateLanIp(self.tb_para["TG4_DPIP"],self.tb_para["SP4_APPIP"]))
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.__generateLanIp(self.tb_para["TG4_DPIP"],self.tb_para["SP4_APPIP"]))

        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0"%(self.tb_para["SP4_APPIP"],self.tb_para['WANEM_DPIP6']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0"%self.tb_para["SP4_APPIP"])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000"%self.tb_para["SP4_APPIP"])
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"

    def __generateLanIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]

    def test_PortFlexibilityDualHomeRouterToInlineRouter(self):
        self.systemVxoaPortFlexibilityTemp()
