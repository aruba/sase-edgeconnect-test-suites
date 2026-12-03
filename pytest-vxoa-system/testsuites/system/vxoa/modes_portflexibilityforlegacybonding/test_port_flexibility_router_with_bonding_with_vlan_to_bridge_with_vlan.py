import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityRouterWithBondingWithVLANToBridgeWithVLAN,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityRouterWithBondingWithVLANToBridgeWithVLAN(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3263:Change from Router with Bonding with VLAN to Bridge with VLAN
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tb_para["SP4_APPIP"], self.tgs[1]['app_ip']], [self.tb_para['SP4_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[None, self.tgs[1]["datapath_ip"].strip()]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x] + ['system bonding disable']
        
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - router with bonding with vlan.")
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s1" % (self.wanIPs[0][0], re.findall(r'.*\.', self.wanIPs[0][0])[0]))
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s1 vlan %s" % (self.tb_para['SP4_VLANIP'], re.findall(r'.*\.', self.tb_para['SP4_VLANIP'])[0], self.tb_para['SP4_VLANID']))
        self.spsessions[0].execute("write memory")
        info = getSystemInfo(self.spsessions[0])
        assert_equal(info['System Mode'], 'router')
        assert_equal(info['Bonding Enabled'], 'yes')
        info = self.spsessions[0].execute("show interface wan0.%s" % self.tb_para['SP4_VLANID'])
        assert_true(self.tb_para['SP4_VLANIP'] in info)
        
    def switchMode(self):
        self.step.genStep("Change to bridge with vlan mode on appliance")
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
        
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s1" % (self.tb_para["SP4_VLANID"], self.tb_para['SP4_VLANIP'], re.findall(r'.*\.', self.tb_para['SP4_VLANIP'])[0]))

    def restoreTgNetwork(self):
        response = self.tgs_info[3]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[3]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[3]['tgsess'].execute("ip route add default via %s dev eth1" % self.__generateTgIp(self.tb_para["TG4_DPIP"], self.tb_para["SP4_APPIP"]))
        self.step.genInfo(self.tgs_info[3]['tgsess'].execute("ip route"))

    def __generateTgIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]
        
    def test_PortFlexibilityRouterWithBondingWithVLANToBridgeWithVLAN(self):
        self.systemVxoaPortFlexibilityTemp()



