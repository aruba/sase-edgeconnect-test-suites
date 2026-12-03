import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToTriInlineRouter1VLANPerInterface,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToTriInlineRouter1VLANPerInterface(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3666:Change from server to Tri Inline Router 1 VLAN per interface
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.vm_config_required = False
        self.flow_test_required = True
        self.reboot_required = False
        self.ips = []
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP11_APPIP'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP15_APPIP'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP10_VLANIP'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP11_VLANIP'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP12_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgs_info[9]['datapath_ip'] = self.tb_para["TG20_DPIP"]
        self.tgs_info[10]['datapath_ip'] = self.tb_para["TG21_DPIP"]
        self.tgs_info[15]['datapath_ip'] = self.tb_para["TG22_DPIP"]
        self.tgdpIPs = [[self.tgs_info[9]['datapath_ip'] , self.tgs[1]['datapath_ip']],
                        [self.tgs_info[10]['datapath_ip'], self.tgs[1]['datapath_ip']],
                        [self.tgs_info[15]['datapath_ip'] , self.tgs[1]['datapath_ip']]]
        self.verify_ip_table = True

    def getOrigModeConfig(self):
        return ['no system routing inline'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Tri Inline Router 1 VLAN per interface mode.")
        ip4 = self.tb_para["SP1_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'
        ip5 = self.tb_para["SP11_APPIP"]
        nexthop5 = re.findall(r'.*\.', ip5)[0] + '1'
        ip6 = self.tb_para["SP15_APPIP"]
        nexthop6 = re.findall(r'.*\.', ip6)[0] + '1'

        ip1 = self.tb_para["SP16_APPIP"]
        nexthop1 = ("0.0.0.0")
        ip2 = self.tb_para["SP17_APPIP"]
        nexthop2 = ("0.0.0.0")
        ip3 = self.tb_para["SP18_APPIP"]
        nexthop3 = ("0.0.0.0")

        vid1 = self.tb_para['SP13_VLANID']
        vid2 = self.tb_para['SP14_VLANID']
        vid3 = self.tb_para['SP15_VLANID']
        vid4 = self.tb_para['SP10_VLANID']
        vid5 = self.tb_para['SP11_VLANID']
        vid6 = self.tb_para['SP12_VLANID']
        vip1 = self.tb_para['SP13_VLANIP']
        vnh1 = ("0.0.0.0")
        vip2 = self.tb_para['SP14_VLANIP']
        vnh2 = ("0.0.0.0")
        vip3 = self.tb_para['SP15_VLANIP']
        vnh3 = ("0.0.0.0")
        vip4 = self.tb_para['SP10_VLANIP']
        vnh4 = re.findall(r'.*\.', vip4)[0] + '1'
        vip5 = self.tb_para['SP11_VLANIP']
        vnh5 = re.findall(r'.*\.', vip5)[0] + '1'
        vip6 = self.tb_para['SP12_VLANIP']
        vnh6 = re.findall(r'.*\.', vip6)[0] + '1'

        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.ips = [ip1, ip2, ip3, ip4, ip5, ip6]
        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5, ip6],
                                      [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5, nexthop6],
                                      ['lan0', 'lan1', "lan2", 'wan0', 'wan1', "wan2"])

        self.configureVlan(self.spsessions[0], [vip1, vip2, vip3, vip4, vip5, vip6],
                           [vnh1, vnh2, vnh3, vnh4, vnh5, vnh6],
                           [vid1, vid2, vid3, vid4, vid5, vid6])

        self.spsessions[0].execute("write memory")
        if self.beyond817:
            self.reboot_required = True

    def after(self):
        response = self.spsessions[0].execute("show system")
        for i in range(len(self.ips)):
            assert_true(self.ips[i] in response)
    
    def configTgNetwork(self):
        self.step.genStep("Change network configuration on tga, tga2 and tga3.")
        # Pre-setup:
        #
        # On local tg, sub interface eth1:2 for testing had already been configured.
        # [root@auto-tga ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1:2
        # # Please read /usr/share/doc/initscripts-*/sysconfig.txt
        # # for the documentation of these parameters.
        # GATEWAY=<redacted-ip>
        # TYPE=Ethernet
        # DEVICE=eth1:2
        # HWADDR=00:0c:29:1a:9b:8b
        # BOOTPROTO=none
        # NETMASK=255.255.255.0
        # IPADDR=<redacted-ip>
        # ONBOOT=yes
        # USERCTL=no
        # PEERDNS=yes
        # IPV6INIT=no
        # [root@auto-tga ~]#
        #
        # [root@auto-tga2 ~]# cat /etc/sysconfig/network-scripts/ifcfg-eth1:2
        # # Please read /usr/share/doc/initscripts-*/sysconfig.txt
        # # for the documentation of these parameters.
        # GATEWAY=<redacted-ip>
        # TYPE=Ethernet
        # DEVICE=eth1:2
        # HWADDR=00:0c:29:f6:30:83
        # BOOTPROTO=none
        # NETMASK=255.255.255.0
        # IPADDR=<redacted-ip>
        # ONBOOT=yes
        # USERCTL=no
        # PEERDNS=yes
        # IPV6INIT=no
        # [root@auto-tga2 ~]#
        #
        # [root @ auto - tga3 ~]  # cat /etc/sysconfig/network-scripts/ifcfg-eth1:2
        # # Please read /usr/share/doc/initscripts-*/sysconfig.txt
        # # for the documentation of these parameters.
        # TYPE = Ethernet
        # DEVICE = eth1:2
        # HWADDR = 00:0c:29:f6:30:83
        # BOOTPROTO = none
        # ONBOOT = yes
        # USERCTL = no
        # PEERDNS = yes
        # IPV6INIT = no
        # IPADDR = <redacted-ip>
        # GATEWAY = <redacted-ip>
        # NETMASK = 255.255.255.0
        # [root @ auto - tga3 ~]  #


        self.step.genStep("On local tg, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[9]['tgsess'].execute("ifup eth1:2")
        response = self.tgs_info[9]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[9]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[9]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP16_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[9]['tgsess'].execute("ip route"))
        self.tgs_info[9]['tgsess'].execute("ifdown eth1:1")

        self.tgs_info[10]['tgsess'].execute("ifup eth1:2")
        response = self.tgs_info[10]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[10]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[10]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP17_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[10]['tgsess'].execute("ip route"))
        self.tgs_info[10]['tgsess'].execute("ifdown eth1:1")

        self.tgs_info[15]['tgsess'].execute("ifup eth1:2")
        response = self.tgs_info[15]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[15]['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[15]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP18_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[15]['tgsess'].execute("ip route"))
        self.tgs_info[15]['tgsess'].execute("ifdown eth1:1")
    
    def restoreTgNetwork(self):
        self.tgs_info[9]['tgsess'].execute("ifdown eth1:2")
        response = self.tgs_info[9]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[9]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[9]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP1_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[9]['tgsess'].execute("ip route"))

        self.tgs_info[10]['tgsess'].execute("ifdown eth1:2")
        response = self.tgs_info[10]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[10]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[10]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP11_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[10]['tgsess'].execute("ip route"))

        self.tgs_info[15]['tgsess'].execute("ifdown eth1:2")
        response = self.tgs_info[15]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[15]['tgsess'].execute("ip route del %s" % x),
            [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[15]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP15_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[15]['tgsess'].execute("ip route"))

    def test_PortFlexibilityServerToTriInlineRouter1VLANPerInterface(self):
        self.systemVxoaPortFlexibilityTemp()

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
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
            # Restore vm configuration
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)