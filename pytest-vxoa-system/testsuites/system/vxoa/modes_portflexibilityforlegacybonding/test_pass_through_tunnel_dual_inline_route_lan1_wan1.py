import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_2,
    pytest.mark.TestPortFlexibilityPassThroughTunnelDualInlineRouteLan1Wan1,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelDualInlineRouteLan1Wan1(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3807:Dual In-Line Router Mode - Lan1 (Lan-If) to WAN1 (Wan-If)
    author: ytan
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tgk", "tgb"]) # This name is from Components section
        self.newLan0IP = self.drive_data['server_to_inlinerouter_lan0_ip'][0]
        self.newTgdp0IP = self.drive_data['server_to_inlinerouter_tgdp_ip'][0]
        self.newLan1IP = self.drive_data['server_to_inlinerouter_lan1_ip'][0]
        self.newTgdp1IP = self.drive_data['server_to_inlinerouter_tgdp1_ip'][0]
        self.tgs_info[0]['datapath_ip'] = self.newTgdp1IP

        self.wanIPs = [[self.tb_para['SP11_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.newTgdp1IP, self.tb_para['TG2_DPIP']]]

    def getOrigModeConfig(self):
        return ['no system routing inline'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - dual inline router.")

        ip1 = self.tb_para['SP1_APPIP']
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip1, nh1))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % ip1)

        ip2 = self.tb_para['SP11_APPIP']
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.spsessions[0].execute("system router rtr3 create interface lan1 lan")
        self.spsessions[0].execute(("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (ip2, nh2))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % ip2)
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router-inline')
        assert_true(self.newLan0IP in sys_info['IP Address (lan0)'])
        assert_true(self.newLan1IP in sys_info['IP Address (lan1)'])
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip1 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip1 in sys_info['IP Address (mgmt0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])

    def configTgNetwork(self):
        self.step.genStep("Change network configuration on tga.")
        # Pre-setup:
        #
        # On local tg, sub interface eth1:1 for testing had already been configured.
        # [root@auto-tga2 ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1:1
        # # Please read /usr/share/doc/initscripts-*/sysconfig.txt
        # # for the documentation of these parameters.
        # GATEWAY=<redacted-ip>
        # TYPE=Ethernet
        # DEVICE=eth1:1
        # HWADDR=00:0c:29:1a:9b:8b
        # BOOTPROTO=none
        # NETMASK=255.255.255.0
        # IPADDR=<redacted-ip>
        # ONBOOT=yes
        # USERCTL=no
        # PEERDNS=yes
        # IPV6INIT=no
        # [root@auto-tga2 ~]#
        #
        # On wanem, below route entry is added.
        # <redacted-ip>/24 via <redacted-ip> dev eth1

        self.step.genStep("On local tg, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[0]['tgsess'].execute("ifup eth1:1")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.newLan1IP)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP11_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def test_PortFlexibilityPassThroughTunnelDualInlineRouteLan1Wan1(self):
        self.systemVxoaPassThroughTunnelTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                pingAbort(self.tgs[0])
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)

            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
