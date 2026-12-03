import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_2,
    pytest.mark.TestPortFlexibilityPassThroughTunnelDualInlineRouterLan0Lan1WithVlanInterfaceToWan0Wan1,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelDualInlineRouterLan0Lan1WithVlanInterfaceToWan0Wan1(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3973:Dual In-Line Router Mode - Lan0 and Lan1 (Lan-If) with VLAN interface to Wan0 and Wan1 (WAN-If)
    author: xtu
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb'  # auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tgj", "tgk", "tgb"])  # This name is from Components section
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['TG2_DPIP']],[self.tb_para['SP11_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG20_DPIP'], self.tb_para['TG2_DPIP']],[self.tb_para['TG5_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.tgs_info[0]['datapath_ip'] = self.tb_para['TG20_DPIP']
        self.tgs_info[1]['datapath_ip'] = self.tb_para['TG5_VLANIP']

    def getOrigModeConfig(self):
        return ["no system routing inline", "no system router rtr1", "no system router rtr2", "no system router rtr3",
                "no system router rtr4"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        ip1 = self.tb_para["SP16_APPIP"]
        nh1 = "0.0.0.0"
        ip2 = self.tb_para["SP17_APPIP"]
        nh2 = "0.0.0.0"
        self.vip2 = self.tb_para["SP14_VLANIP"]
        vid2 = self.tb_para["SP14_VLANID"]

        ip3 = self.tb_para["SP1_APPIP"]
        nh3 = re.findall(r'.*\.', ip3)[0] + '1'
        ip4 = self.tb_para["SP11_APPIP"]
        nh4 = re.findall(r'.*\.', ip4)[0] + '1'

        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4], [nh1, nh2, nh3, nh4],
                                      ['lan0', 'lan1', 'wan0', 'wan1'])
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vip2, vid2))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.vip2)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 0" % self.vip2)
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        assert_true(ip2 in sys_info['IP Address (lan1)'])
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip3 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip3 in sys_info['IP Address (mgmt0)'])
        assert_true(ip4 in sys_info['IP Address (wan1)'])

        response = self.spsessions[0].execute("show interfaces lan1.%s" % vid2)
        assert_true(self.vip2 in response)

    def configTgNetwork(self):
        self.step.genStep("On tga, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[0]['tgsess'].execute("ifup eth1:2")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para["SP16_APPIP"])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1")

        self.step.genStep("On tga2, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.vip2)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:2")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP1_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP11_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelDualInlineRouterLan0Lan1WithVlanInterfaceToWan0Wan1(self):
        self.systemVxoaPassThroughTunnelTemp()
