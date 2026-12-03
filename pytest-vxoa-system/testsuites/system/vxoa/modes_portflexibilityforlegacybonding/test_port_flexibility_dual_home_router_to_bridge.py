import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualHomeRouterToBridge,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualHomeRouterToBridge(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3281:Change from Dual Home Router to Bridge
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'bridge'
        self.tgs[0]['datapath_ip'] = self.drive_data['inlinerouter_to_bridge_tgdp_ip'][0]
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - dual home router.")
        ip1 = self.tb_para["SP4_APPIP"]
        nh1 = self.tb_para["WANEM_DPIP6"]
        ip2 = self.tb_para["SP6_APPIP"]
        nh2 = self.tb_para["WANEM_DPIP7"]
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1, nh1, ip2, nh2))
        self.spsessions[0].execute("write memory")
        info = getSystemInfo(self.spsessions[0])
        assert_equal(info['System Mode'], 'router')

    def switchMode(self):
        self.step.genStep("Switch appliance from dual home router to bridge mode.")
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s1" % (self.wanIPs[0][0], re.findall(r'.*\.', self.wanIPs[0][0])[0]))
        self.spsessions[0].execute("write memory")
        # Because of bug 31783, flowing steps were added.
        time.sleep(90)
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.reboot_required = False
    
    def configTgNetwork(self):
        self.step.genStep("Change network configuration on tga.")
        # Pre-setup:
        #
        # On local tg, sub interface eth1:1 for testing had already been configured.
        # [root@auto-tgd ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1:1
        # # Please read /usr/share/doc/initscripts-*/sysconfig.txt
        # # for the documentation of these parameters.
        # GATEWAY=<redacted-ip>
        # TYPE=Ethernet
        # DEVICE=eth1:1
        # HWADDR=00:0c:29:ed:55:e1
        # BOOTPROTO=none
        # NETMASK=255.255.255.0
        # IPADDR=<redacted-ip>
        # ONBOOT=yes
        # USERCTL=no
        # PEERDNS=yes
        # IPV6INIT=no
        # [root@auto-tgd ~]# 
        
        self.step.genStep("On local tg, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs[0]['tgsess'].execute("ip route add default via %s" % self.wanIPs[0][0])
        self.step.genInfo("Ip routes: %s." % self.tgs[0]['tgsess'].execute("ip route"))
    
    def restoreTgNetwork(self):
        response = self.tgs[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs[0]['tgsess'].execute("ip route add default via %s" % self.__generateTgIp(self.tb_para["TG4_DPIP"], self.tb_para["SP4_APPIP"]))
        self.step.genInfo("Ip routes: %s." % self.tgs[0]['tgsess'].execute("ip route"))

    def __generateTgIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]
    
    def after(self):
        if self.beyond817: self.reboot_required = True
    
    def test_PortFlexibilityDualHomeRouterToBridge(self):
        self.systemVxoaPortFlexibilityTemp()
