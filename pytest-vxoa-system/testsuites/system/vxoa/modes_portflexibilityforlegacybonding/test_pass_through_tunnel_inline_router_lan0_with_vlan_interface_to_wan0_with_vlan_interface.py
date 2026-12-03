import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_3,
    pytest.mark.TestPortFlexibilityPassThroughTunnelInlineRouterLan0WithVlanInterfaceToWan0WithVlanInterface,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelInlineRouterLan0WithVlanInterfaceToWan0WithVlanInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3972:Single Inline-Router Mode - Lan0, LAN-If with VLAN interface to WAN0, Wan-If with VLAN interface
    author: xtu
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tgj", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP10_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG4_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.tgs_info[0]['datapath_ip'] = self.tb_para['TG4_VLANIP']

    def getOrigModeConfig(self):
        return ["no system routing inline", "no system router rtr1", "no system router rtr2"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        ip1 = self.tb_para["SP16_APPIP"]
        nh1 = "0.0.0.0"
        self.vip1 = self.tb_para["SP13_VLANIP"]
        vid1 = self.tb_para["SP13_VLANID"]

        ip2 = self.tb_para["SP1_APPIP"]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        vip2 = self.tb_para["SP10_VLANIP"]
        vid2 = self.tb_para["SP10_VLANID"]
        vnh2 = re.findall(r'.*\.', vip2)[0] + '1'

        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2], [nh1, nh2], ['lan0', 'wan0'])
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vip1, vid1))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.vip1)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.vip1)
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (vip2, vnh2, vid2))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % vip2)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 1000" % vip2)
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip2 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip2 in sys_info['IP Address (mgmt0)'])

        response = self.spsessions[0].execute("show interfaces lan0.%s" % vid1)
        assert_true(self.vip1 in response)

        response = self.spsessions[0].execute("show interfaces wan0.%s" % vid2)
        assert_true(vip2 in response)

    def configTgNetwork(self):
        self.step.genStep("On tga, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.vip1)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP1_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelInlineRouterLan0WithVlanInterfaceToWan0WithVlanInterface(self):
        self.systemVxoaPassThroughTunnelTemp()
