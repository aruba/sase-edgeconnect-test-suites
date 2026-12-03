import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToInlineRouterWithBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToInlineRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3221:Change from Server to Inline Router with Bonding
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.reboot_required = True
        self.bonding_enabled = True
        self.vm_config_required = True
        self.flow_test_required = False
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.newLan0IP = self.drive_data['server_to_inlinerouter_lan0_ip'][0]
        self.tgs[0] = self.tgs_info[9]
        self.tgs[0]['datapath_ip'] = self.drive_data['server_to_inlinerouter_tgdp_ip'][0]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return ['no system routing inline', 'system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Inline Router mode with bonding mode.")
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
        # Appliance will become disconnected as soon as bonding is enabled when switching to router mode
        # So will not enable bonding in this phase
        self.reboot()
        self.configVmNetwork()
        # Mgmt ip will be changed to <redacted-ip> after switching to router mode
        self.sps[0]['mgmt_addr'] = self.drive_data['new_mgmtip'][0]
        self.spsessions[0] = ApplianceSession(self.sps[0])
        # Enable bonding after appliance comes to Router mode
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()
    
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
        self.tgs[0]['tgsess'].execute("ifup eth1:1")
        response = self.tgs[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs[0]['tgsess'].execute("ip route add default via %s" % self.newLan0IP)
        self.step.genInfo("Ip routes: %s." % self.tgs[0]['tgsess'].execute("ip route"))
    
    def restoreTgNetwork(self):
        self.tgs[0]['tgsess'].execute("ifdown eth1:1")
        response = self.tgs[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['WANEM_DPIP1'])
        self.step.genInfo("Ip routes: %s." % self.tgs[0]['tgsess'].execute("ip route"))

    def test_PortFlexibilityServerToInlineRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
