import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase4,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibility6InterfaceWanRouterTo5InterfaceRouter,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibility6InterfaceWanRouterTo5InterfaceRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3636:Change from 6 interface WAN Router to 5 interface Router
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router'
        #self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tgs[1]['app_ip']],
        #               [self.tb_para['SP11_APPIP'], self.tgs[1]['app_ip']],
        #               [self.tb_para['SP15_APPIP'], self.tgs[1]['app_ip']],
        #               [self.tb_para['SP16_APPIP'], self.tgs[1]['app_ip']],
        #               [self.tb_para['SP17_APPIP'], self.tgs[1]['app_ip']]]
        #self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']],
        #                [self.tb_para['TG12_DPIP'], self.tgs[1]['datapath_ip']],
        #                [self.tb_para['TG15_DPIP'], self.tgs[1]['datapath_ip']],
        #                [self.tb_para['TG20_DPIP'], self.tgs[1]['datapath_ip']],
        #                [self.tb_para['TG21_DPIP'], self.tgs[1]['datapath_ip']]]
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP17_APPIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']],
                        [self.tb_para['TG21_DPIP'], self.tgs[1]['datapath_ip']]]
        self.tgs_info[9]['datapath_ip'] = self.tb_para['TG20_DPIP']
        self.tgs_info[10]['datapath_ip'] = self.tb_para['TG21_DPIP']
        self.ips = []
        self.vm_config_required = False
        self.reboot_required = False

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - 6 Interface Wan router.")
        ip1 = self.tb_para["SP1_APPIP"]
        nexthop1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para["SP11_APPIP"]
        nexthop2 = re.findall(r'.*\.', ip2)[0] + '1'
        ip3 = self.tb_para["SP15_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'
        ip4 = self.tb_para["SP16_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'
        ip5 = self.tb_para["SP17_APPIP"]
        nexthop5 = re.findall(r'.*\.', ip5)[0] + '1'
        ip6 = self.tb_para["SP18_APPIP"]
        nexthop6 = re.findall(r'.*\.', ip6)[0] + '1'

        # self.reboot()
        # self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        # self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        # self.spsessions[0].close()
        # self.spsessions[0] = ApplianceSession(self.sps[0])

        self.configureRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5, ip6], [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5, nexthop6], ['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.spsessions[0].execute("write memory")
        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        self.ips = [ip1, ip2, ip3, ip4, ip5]

    def switchMode(self):
        self.step.genStep("Switch appliance from 6 Interface Wan router to 5 Interface router mode.")
        self.spsessions[0].execute("no system router rtr6")
        self.spsessions[0].execute("write memory")

    def after(self):
        response = self.spsessions[0].execute("show system")
        for i in range(len(self.ips)):
            assert_true(self.ips[i] in response)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def configTgNetwork(self):
        self.step.genStep("Change network configuration on tga and tga2.")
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

        self.step.genStep("On local tg, add a new route entry to the subnet of appliance wan side.")
        self.tgs_info[9]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[9]['tgsess'].execute("ifdown eth1:1")
        response = self.tgs_info[9]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[9]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[9]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP16_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[9]['tgsess'].execute("ip route"))

        self.tgs_info[10]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[10]['tgsess'].execute("ifdown eth1:1")
        response = self.tgs_info[10]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[10]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[10]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP17_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[10]['tgsess'].execute("ip route"))
        self.tgs_info[10]['tgsess'].execute("ifdown eth1:1")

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

    def test_TestPortFlexibility6InterfaceWanRouterTo5InterfaceRouter(self):
        self.systemVxoaPortFlexibilityTemp()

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
            # self.restoreVmNetwork()
            session.waitForAppliancesToReboot([self.spsessions[0]])
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)