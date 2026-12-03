import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityRouterWithBondingToInlineRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityRouterWithBondingToInlineRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3245:Change from Router with Bonding to Inline Router
    author: ytan
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return ["no system router rtr1"] + ["no system router rtr2"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x] + ["system bonding disable"]

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - router with bonding.")
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s1" % (self.wanIPs[0][0], re.findall(r'.*\.', self.wanIPs[0][0])[0]))
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        info = getSystemInfo(self.spsessions[0])
        assert_equal(info['System Mode'], 'router')
        assert_equal(info['Bonding Enabled'], 'yes')

    def switchMode(self):
        self.step.genStep("Switch appliance from Router with Bonding mode to Inline Router.")
        sys_info = getSystemInfo(self.spsessions[0])
        ip2 = self.__generateLanIp(self.tb_para["TG4_DPIP"],self.tb_para["SP4_APPIP"])

        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("system router rtr1 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan 0"%(self.tb_para["SP4_APPIP"],sys_info["Next Hop"]))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0"%self.tb_para["SP4_APPIP"])
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 4000"%self.tb_para["SP4_APPIP"])

        self.spsessions[0].execute("system router rtr2 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan 0" % ip2)
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("system bonding disable")
        self.spsessions[0].execute("write memory")

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"

    def __generateLanIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]
    
    def test_PortFlexibilityRouterWithBondingToInlineRouter(self):
        self.systemVxoaPortFlexibilityTemp()
