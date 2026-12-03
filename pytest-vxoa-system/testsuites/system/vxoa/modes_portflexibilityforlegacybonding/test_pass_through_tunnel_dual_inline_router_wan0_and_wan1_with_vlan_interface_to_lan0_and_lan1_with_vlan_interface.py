import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_2,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelDualInlineRouterWan0Wan1WithVlanInterfaceToLan0Lan1WithVlanInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-4066:Dual Inline Router Mode - Wan0 and Wan1 (Lan-If) with VLAN to Lan0 abd Lan1 (Wan-If) with VLAN
    author: xtu
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tga", "tgl", "tgb"]) # This name is from Components section
        self.tgs_info[1]["datapath_ip"] = self.tb_para['TG2_VLANIP']
        self.wanIPs = [[self.tb_para['SP16_APPIP'], self.tb_para['TG2_DPIP']],[self.tb_para['SP14_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']],[self.tb_para['TG2_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return ['no system routing inline', "no system router rtr1", "no system router rtr2", "no system router rtr3",
                "no system router rtr4"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - dual inline router.")
        ip1 = self.tb_para["SP1_APPIP"]
        nh1 = "0.0.0.0"
        ip2 = self.tb_para["SP11_APPIP"]
        nh2 = "0.0.0.0"
        self.vip2 = self.tb_para['SP11_VLANIP']
        vid2 = self.tb_para['SP11_VLANID']
        ip3 = self.tb_para['SP16_APPIP']
        nh3 = re.findall(r'.*\.', ip3)[0] + '1'
        ip4 = self.tb_para['SP17_APPIP']
        nh4 = re.findall(r'.*\.', ip4)[0] + '1'
        vip4 = self.tb_para['SP14_VLANIP']
        vid4 = self.tb_para['SP14_VLANID']
        vnh4 = re.findall(r'.*\.', vip4)[0] + '1'

        ips = [ip1, ip2, ip3, ip4]
        nexthops = [nh1, nh2, nh3, nh4]
        for i in range(8):
            self.spsessions[0].execute("no system router rtr%d" % (i + 1))
        for i in range(2):
            self.spsessions[0].execute("system router rtr%d create interface wan%s lan" % (i+1, i))
            self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+1, ips[i], nexthops[i]))
            self.spsessions[0].execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, ips[i]))
            self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 0" % (i+1, ips[i]))
            self.spsessions[0].execute("system router rtr%d create interface lan%s wan" % (i+3, i))
            self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+3, ips[i+2], nexthops[i+2]))
            self.spsessions[0].execute("system router rtr%d ip %s inbound-max-bw 0" % (i+3, ips[i+2]))
            self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+3, ips[i+2]))
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vip2, vid2))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.vip2)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 0" % self.vip2)
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop 0.0.0.0 vlan %s" % (vip4, vid4))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % vip4)
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 1000" % vip4)
        self.spsessions[0].execute("write memory")
        time.sleep(10)
        sys_info = getSystemInfo(self.spsessions[0])
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip1 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip1 in sys_info['IP Address (mgmt0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])
        assert_true(ip3 in sys_info['IP Address (lan0)'])
        assert_true(ip4 in sys_info['IP Address (lan1)'])

        response = self.spsessions[0].execute("show interfaces wan1.%s" % vid2)
        assert_true(self.vip2 in response)
        response = self.spsessions[0].execute("show interfaces lan1.%s" % vid4)
        assert_true(vip4 in response)

    def configTgNetwork(self):
        self.step.genStep("On tga5, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; ifup eth1; sleep 5;  ifdown eth1:1; ifdown eth1:2")
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.vip2)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP11_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelDualInlineRouterWan0Wan1WithVlanInterfaceToLan0Lan1WithVlanInterface(self):
        self.systemVxoaPassThroughTunnelTemp()