import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToInlineRouter,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToInlineRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3220:Change from Server to Inline Router
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tgj", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'router-inline'
        self.wanIPs = [[self.tgs_info[0]['app_ip'], self.tgs_info[1]['app_ip']]]
        self.newLan0IP = self.drive_data['server_to_inlinerouter_lan0_ip'][0]
        self.tgs_info[0]['datapath_ip'] = self.drive_data['server_to_inlinerouter_tgdp_ip'][0]
        self.tgdpIPs = [[self.tgs_info[0]['datapath_ip'], self.tgs_info[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return ['no system routing inline'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Inline Router mode.")
        self.spsessions[0].execute("system mode router")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.wanIPs[0][0], self.tb_para['WANEM_DPIP1']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.wanIPs[0][0])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.wanIPs[0][0])
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")
    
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
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.newLan0IP)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))
    
    def restoreTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['WANEM_DPIP1'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def test_PortFlexibilityServerToInlineRouter(self):
        self.systemVxoaPortFlexibilityTemp()
