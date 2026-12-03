import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityDualBridgeToDualInlineRouter,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualBridgeToDualInlineRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3270:Change from Dual Bridge to Dual Inline Router
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.newLan0IP = self.drive_data['bridge_to_inlinerouter_lan0_ip'][0]
        self.tgs[0]['datapath_ip'] = self.drive_data['bridge_to_inlinerouter_tgdp_ip'][0]
        self.newLan1IP = self.drive_data['bridge_to_inlinerouter_lan1_ip'][0]
        self.tgs[0]['datapath_ip1'] = self.drive_data['bridge_to_inlinerouter_tgdp1_ip'][0]

        self.wanIPs = [[self.tb_para['SP3_APPIP'], self.tgs[1]['app_ip']], [self.tb_para['SP5_APPIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']], [self.tgs[0]['datapath_ip1'], self.tgs[1]['datapath_ip']]]
        self.verify_ip_table = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Bridge to Dual Inline-Router mode.")
        self.spsessions[0].execute("system mode router")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.wanIPs[0][0], self.tb_para['WANEM_DPIP4']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.wanIPs[0][0])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.wanIPs[0][0])

        self.spsessions[0].execute("system router rtr3 create interface lan1 lan")
        self.spsessions[0].execute(("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.wanIPs[1][0], self.tb_para['WANEM_DPIP5']))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % self.wanIPs[1][0])
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % self.wanIPs[1][0])
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")
    
    def configTgNetwork(self):
        self.step.genStep("Change network configuration on tgc1 and tgc2.")
        # Pre-setup:
        #
        # On local tg, sub interface eth1:1 for testing had already been configured.
        # [root@auto-tgc ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1:1
        # # Please read /usr/share/doc/initscripts-*/sysconfig.txt
        # # for the documentation of these parameters.
        # GATEWAY=<redacted-ip>
        # TYPE=Ethernet
        # DEVICE=eth1:1
        # HWADDR=00:0c:29:f3:55:a2
        # BOOTPROTO=none
        # NETMASK=255.255.255.0
        # IPADDR=<redacted-ip>
        # ONBOOT=yes
        # USERCTL=no
        # PEERDNS=yes
        # IPV6INIT=no
        # [root@auto-tgc ~]# 
        #
        # Also config eth1:1 on tgc2:GATEWAY=<redacted-ip>, IPADDR=<redacted-ip>
        # On wanem, below route entry is added.
        # <redacted-ip>/24 via <redacted-ip> dev eth4
        # <redacted-ip>/24 via <redacted-ip> dev eth5

        self.step.genStep("On local tgc1, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[0]['tgsess'].execute("ifup eth1:1")
        response = self.tgs[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs[0]['tgsess'].execute("ip route add default via %s" % self.newLan0IP)
        self.step.genInfo("Ip routes: %s." % self.tgs[0]['tgsess'].execute("ip route"))
        self.tgs[0]['datapath_ip'] = self.tgs[0]['datapath_ip']

        self.step.genStep("On local tgc2, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[4]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[4]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[4]['tgsess'].execute("ip route add default via %s" % self.newLan1IP)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[4]['tgsess'].execute("ip route"))
        self.tgs_info[4]['datapath_ip'] = self.tgs[0]['datapath_ip1']
    
    def restoreTgNetwork(self):
        self.tgs_info[2]['tgsess'].execute("ip route del default via %s" % self.newLan0IP)
        self.tgs_info[2]['tgsess'].execute("ip route add default via %s" % self.wanIPs[0][0])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[2]['tgsess'].execute("ip route"))

        self.tgs_info[4]['tgsess'].execute("ip route del default via %s" % self.newLan1IP)
        self.tgs_info[4]['tgsess'].execute("ip route add default via %s" % self.wanIPs[1][0])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[4]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True
    
    def test_PortFlexibilityDualBridgeToDualInlineRouter(self):
        self.systemVxoaPortFlexibilityTemp()
