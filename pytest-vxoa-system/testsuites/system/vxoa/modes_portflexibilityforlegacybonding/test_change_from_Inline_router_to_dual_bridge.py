import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_1,
    pytest.mark.TestChangeFromInlineRouterToDualBridge,
    pytest.mark.running_on_vxc_vxd
]
class TestChangeFromInlineRouterToDualBridge(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3233:Change from Inline Router to Dual Bridge
    author: ytan
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
        self.routeCmds_tg1 = []
        self.routeCmds_tg2 = []

    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tb_para["SP4_APPIP"], self.tgs[1]['app_ip']],[self.tb_para["SP6_APPIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[None, self.tgs[1]["datapath_ip"].strip()], [None, self.tgs[1]["datapath_ip"].strip()]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def before(self):
        self.step.genStep("Pre-setup: switch to original mode - inline-router mode.")
        for interface in ['lan1', 'wan1']:
            router = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and interface in x][0].split()[2]
            self.spsessions[0].execute('no system router %s' % router)
        self.spsessions[0].execute("write memory")

    def switchMode(self):
        self.step.genStep("Change to bridge mode on appliance")
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s"%(self.tb_para["SP4_APPIP"], self.__getNextHop(self.tb_para["SP4_APPIP"]),self.tb_para["SP6_APPIP"], self.__getNextHop(self.tb_para["SP6_APPIP"])))
        self.spsessions[0].execute("write memory")

    def configTgNetwork(self):
        self.step.genStep("Change tgd network configuration:")
        self.tgdpIPs[0][0] = self.__generateTgIp(self.tb_para["SP4_APPIP"],self.tb_para["TG4_DPIP"])
        self.tgs_info[3]['datapath_ip'] = self.tgdpIPs[0][0]
        self.tgdpIPs[1][0] = self.__generateTgIp(self.tb_para["SP6_APPIP"],self.tb_para["TG6_DPIP"])
        self.tgs_info[5]['datapath_ip'] = self.tgdpIPs[1][0]

        response = self.tgs_info[3]['tgsess'].execute("ip route")
        self.step.genInfo(response)
        self.routeCmds_tg1 = [x for x in response.splitlines() if 'default via' in x]
        for cmd in self.routeCmds_tg1:
            printCliError(self.tgs_info[3]['tgsess'].execute("ip route del %s" % cmd))

        self.tgs_info[3]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["SP4_APPIP"])

        # #TG6_DPIP
        self.tgs_info[5]['tgsess'].execute("ifdown eth1:1")
        self.tgs_info[5]['tgsess'].execute("ifup eth1:1")
        response = self.tgs_info[5]['tgsess'].execute("ip route")
        self.step.genInfo(response)
        self.routeCmds_tg2 = [x for x in response.splitlines() if 'default via' in x]
        for cmd in self.routeCmds_tg2:
            printCliError(self.tgs_info[5]['tgsess'].execute("ip route del %s" % cmd))
        
        self.tgs_info[5]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["SP6_APPIP"])

    def restoreTgNetwork(self):
        self.tgs_info[3]['tgsess'].execute("ip route del default via %s dev eth1" % self.tb_para["SP4_APPIP"])
        self.tgs_info[3]['tgsess'].execute("ip route add default via %s dev eth1" % self.__generateTgIp(self.tb_para["TG4_DPIP"], self.tb_para["SP4_APPIP"]))

        self.tgs_info[5]['tgsess'].execute("ip route del default via %s dev eth1" % self.tb_para["SP6_APPIP"])
        self.tgs_info[5]['tgsess'].execute("ip route add default via %s dev eth1" % self.__generateTgIp(self.tb_para["TG6_DPIP"], self.tb_para["SP6_APPIP"]))

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"

    def __generateTgIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]

    def test_ChangeFromInlineRouterToDualBridge(self):
        self.systemVxoaPortFlexibilityTemp()



