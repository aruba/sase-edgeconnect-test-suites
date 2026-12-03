import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_3,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelInlineRouterWan0WithSecondaryInterfaceToLan0WithSecondaryInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-4054:Single inline-Router Mode - Wan0 with sec int, LAN-if to LAN0, WAN-if with sec int
    author: xtu
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP16_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]]
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return ['no system routing inline', "no system router rtr1", "no system router rtr2"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - inline router.")
        ip1 = self.tb_para['SP16_APPIP']
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip1_sec = "%s%s" % (re.findall(r'.*\.', ip1)[0], int(re.findall(r'\d+$', ip1)[0]) + 1)
        ip2 = self.tb_para['SP1_APPIP']
        self.ip2_sec = "%s%s" % (re.findall(r'.*\.', ip2)[0], int(re.findall(r'\d+$', ip2)[0]) + 1)
        self.wanIPs[0][0] = ip1_sec

        for i in range(8):
            self.spsessions[0].execute("no system router rtr%d" % (i + 1))
        self.spsessions[0].execute("system router rtr1 create interface wan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % ip2)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system router rtr2 create interface lan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip1, nh1))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % ip1)
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.ip2_sec)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.ip2_sec)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.ip2_sec)
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip1_sec, nh1))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip1_sec)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % ip1_sec)
        self.spsessions[0].execute("write memory")
        time.sleep(10)

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip2 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip2 in sys_info['IP Address (mgmt0)'])

        response = self.spsessions[0].execute("show interfaces wan0")
        assert_true(self.ip2_sec in response)
        response = self.spsessions[0].execute("show interfaces lan0")
        assert_true(ip1_sec in response)

    def configTgNetwork(self):
        self.step.genStep("On tga4, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.ip2_sec)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP1_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelInlineRouterWan0WithSecondaryInterfaceToLan0WithSecondaryInterface(self):
        self.systemVxoaPassThroughTunnelTemp()