import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityRouterWithBondingToBridge,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityRouterWithBondingToBridge(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3261:Change from Router with Bonding to Bridge
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tb_para["SP4_APPIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[None, self.tgs[1]["datapath_ip"].strip()]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x] + ['system bonding disable']
        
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
        self.step.genStep("Change to bridge mode on appliance")
        self.spsessions[0].execute("system bonding disable")
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s1" % (self.wanIPs[0][0], re.findall(r'.*\.', self.wanIPs[0][0])[0]))
        self.spsessions[0].execute("write memory")

    def configTgNetwork(self):
        self.step.genStep("Change tgd network configuration:")
        self.tgdpIPs[0][0] = self.__generateTgIp(self.tb_para["SP4_APPIP"],self.tb_para["TG4_DPIP"])
        self.tgs_info[3]['datapath_ip'] = self.tgdpIPs[0][0]
        response = self.tgs_info[3]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[3]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[3]['tgsess'].execute("ip route add default via %s dev eth1" % self.wanIPs[0][0])
        self.step.genInfo(self.tgs_info[3]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[3]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[3]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[3]['tgsess'].execute("ip route add default via %s dev eth1" % self.__generateTgIp(self.tb_para["TG4_DPIP"], self.tb_para["SP4_APPIP"]))
        self.step.genInfo(self.tgs_info[3]['tgsess'].execute("ip route"))

    def __generateTgIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]
        
    def test_PortFlexibilityRouterWithBondingToBridge(self):
        self.systemVxoaPortFlexibilityTemp()
