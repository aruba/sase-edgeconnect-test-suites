import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_3,
    pytest.mark.TestPortFlexibilityPassThroughTunnelTriInlineRouterWan0ToLan2,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelTriInlineRouterWan0ToLan2(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3801:Tri In-Line Router Mode - Wan0 (Lan-If) to Lan2 (Wan-If)
    author: xtu
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP18_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]]
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return ['no system routing inline'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        ip4 = self.tb_para["SP16_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'
        ip5 = self.tb_para["SP17_APPIP"]
        nexthop5 = re.findall(r'.*\.', ip5)[0] + '1'
        ip6 = self.tb_para["SP18_APPIP"]
        nexthop6 = re.findall(r'.*\.', ip6)[0] + '1'

        ip1 = self.tb_para["SP1_APPIP"]
        nexthop1 = "0.0.0.0"
        ip2 = self.tb_para["SP11_APPIP"]
        nexthop2 = "0.0.0.0"
        ip3 = self.tb_para["SP15_APPIP"]
        nexthop3 = "0.0.0.0"

        ips = [ip1, ip2, ip3, ip4, ip5, ip6]
        nexthops = [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5, nexthop6]
        for i in range(8):
            self.spsessions[0].execute("no system router rtr%d" % (i + 1))
        for i in range(3):
            self.spsessions[0].execute("system router rtr%d create interface wan%s lan" % (i+1, i))
            self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+1, ips[i], nexthops[i]))
            self.spsessions[0].execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, ips[i]))
            self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 0" % (i+1, ips[i]))
        for i in range(3):
            self.spsessions[0].execute("system router rtr%d create interface lan%s wan" % (i+4, i))
            self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+4, ips[i+3], nexthops[i+3]))
            self.spsessions[0].execute("system router rtr%d ip %s inbound-max-bw 0" % (i+4, ips[i+3]))
            self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+4, ips[i+3]))
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip1 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip1 in sys_info['IP Address (mgmt0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])
        assert_true(ip3 in sys_info['IP Address (wan2)'])
        assert_true(ip4 in sys_info['IP Address (lan0)'])
        assert_true(ip5 in sys_info['IP Address (lan1)'])
        assert_true(ip6 in sys_info['IP Address (lan2)'])

    def configTgNetwork(self):
        self.step.genStep("On tga4, restart eth1 to restore network.")
        response = self.tgs_info[0]['tgsess'].execute("ifdown eth1; ifup eth1; sleep 5;  ifdown eth1:1; ifdown eth1:2")

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelTriInlineRouterWan0ToLan2(self):
        self.systemVxoaPassThroughTunnelTemp()
