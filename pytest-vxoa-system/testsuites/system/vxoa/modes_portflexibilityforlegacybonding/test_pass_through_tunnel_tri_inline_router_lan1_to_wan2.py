import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityPassThroughTunnelTriInlineRouterLan1ToWan2,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelTriInlineRouterLan1ToWan2(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3772:Tri In-Line Router Mode - Lan1 (Lan-If) to WAN2 (Wan-If)
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tge", "tgd"]) # This name is from Components section
        self.newLan0IP = self.drive_data['bridge_to_inlinerouter_lan0_ip'][0]
        self.newLan1IP = self.drive_data['bridge_to_inlinerouter_lan1_ip'][0]
        self.newTgdp1IP = self.drive_data['bridge_to_inlinerouter_tgdp1_ip'][0]
        self.tgs_info[0]['datapath_ip'] = self.newTgdp1IP
        self.newLan2IP = self.drive_data['bridge_to_inlinerouter_lan2_ip'][0]
        self.wanIPs = [[self.tb_para['SP13_APPIP'], self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.newTgdp1IP, self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        ip4 = self.tb_para["SP3_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'
        ip5 = self.tb_para["SP5_APPIP"]
        nexthop5 = re.findall(r'.*\.', ip5)[0] + '1'
        ip6 = self.tb_para["SP13_APPIP"]
        nexthop6 = re.findall(r'.*\.', ip6)[0] + '1'

        ip1 = self.newLan0IP
        nexthop1 = ("0.0.0.0")
        ip2 = self.newLan1IP
        nexthop2 = ("0.0.0.0")
        ip3 = self.newLan2IP
        nexthop3 = ("0.0.0.0")

        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5, ip6],
                                      [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5, nexthop6],
                                      ['lan0', 'lan1', "lan2", 'wan0', 'wan1', "wan2"])

        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        assert_true(ip2 in sys_info['IP Address (lan1)'])
        assert_true(ip3 in sys_info['IP Address (lan2)'])
        assert_true(ip4 in sys_info['IP Address (wan0)'])
        assert_true(ip5 in sys_info['IP Address (wan1)'])
        assert_true(ip6 in sys_info['IP Address (wan2)'])

    def configTgNetwork(self):
        self.step.genStep("Change network configuration on tgc2.")
        # Pre-setup:
        #
        # On local tgc2, sub interface eth1:1 for testing had already been configured.
        # [root@auto-tgc2 ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1:1
        # # Please read /usr/share/doc/initscripts-*/sysconfig.txt
        # # for the documentation of these parameters.
        # GATEWAY=<redacted-ip>
        # TYPE=Ethernet
        # DEVICE=eth1:1
        # HWADDR=00:0c:29:c7:b4:f4
        # BOOTPROTO=none
        # NETMASK=255.255.255.0
        # IPADDR=<redacted-ip>
        # ONBOOT=yes
        # USERCTL=no
        # PEERDNS=yes
        # IPV6INIT=no
        # [root@auto-tgc2 ~]#
        # On wanem, below route entries are added.
        # <redacted-ip>/24 via <redacted-ip> dev eth5

        self.step.genStep("On local tgc2, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[0]['tgsess'].execute("ifup eth1:1")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.newLan1IP)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP5_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelTriInlineRouterLan1ToWan2(self):
        self.systemVxoaPassThroughTunnelTemp()
