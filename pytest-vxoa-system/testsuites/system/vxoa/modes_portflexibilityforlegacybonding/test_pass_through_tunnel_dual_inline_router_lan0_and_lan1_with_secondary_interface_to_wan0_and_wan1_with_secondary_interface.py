import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_1,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelDualInlineRouterLan0Lan1WithSecondaryInterfaceToWan0Wan1WithSecondaryInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3905:Dual In-Line Router Mode - Lan0 and Lan1(Lan-If) with sec int to Wan0 and Wan1(WAN-If) with sec int
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tgc", "tge", "tgd"]) # This name is from Components section
        self.newLan0IP = self.drive_data['bridge_to_inlinerouter_lan0_ip'][0]
        self.newTgdp0IP = self.drive_data['bridge_to_inlinerouter_tgdp_ip'][0]
        self.tgs_info[0]['datapath_ip'] = self.newTgdp0IP
        self.newLan1IP = self.drive_data['bridge_to_inlinerouter_lan1_ip'][0]
        self.newTgdp1IP = self.drive_data['bridge_to_inlinerouter_tgdp1_ip'][0]
        self.tgs_info[1]['datapath_ip'] = self.newTgdp1IP
        self.wanIPs = [[self.tb_para['SP3_APPIP'], self.tb_para['TG4_DPIP']], ["", self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.newTgdp0IP, self.tb_para['TG4_DPIP']], [self.newTgdp1IP, self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return ["no system routing inline", "no system router rtr1", "no system router rtr2", "no system router rtr3", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        ip1 = self.newLan0IP
        nexthop1 = "0.0.0.0"
        ip2 = self.newLan1IP
        nexthop2 = "0.0.0.0"
        self.ip2_sec = "%s%s" % (re.findall(r'.*\.', ip2)[0], int(re.findall(r'\d+$', ip2)[0]) + 1)

        ip3 = self.tb_para["SP3_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'
        ip4 = self.tb_para["SP5_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'
        ip4_sec = "%s%s" % (re.findall(r'.*\.', ip4)[0], int(re.findall(r'\d+$', ip4)[0]) + 1)
        nh4_sec = re.findall(r'.*\.', ip4_sec)[0] + '1'
        self.wanIPs[1][0] = ip4_sec

        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4],
                                      [nexthop1, nexthop2, nexthop3, nexthop4], ['lan0', 'lan1', 'wan0', 'wan1'])
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop 0.0.0.0" % self.ip2_sec)
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.ip2_sec)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 0" % self.ip2_sec)
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s" % (ip4_sec, nh4_sec))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % ip4_sec)
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 1000" % ip4_sec)
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        assert_true(ip2 in sys_info['IP Address (lan1)'])
        assert_true(ip3 in sys_info['IP Address (wan0)'])
        assert_true(ip4 in sys_info['IP Address (wan1)'])

        response = self.spsessions[0].execute("show interfaces lan1")
        assert_true(self.ip2_sec in response)
        response = self.spsessions[0].execute("show interfaces wan1")
        assert_true(nh4_sec in response)

    def configTgNetwork(self):
        self.step.genStep("On tgc, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[0]['tgsess'].execute("ifup eth1:1")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.newLan0IP)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))
        self.step.genStep("On tgc2, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.ip2_sec)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP3_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP5_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelDualInlineRouterLan0Lan1WithSecondaryInterfaceToWan0Wan1WithSecondaryInterface(self):
        self.systemVxoaPassThroughTunnelTemp()
