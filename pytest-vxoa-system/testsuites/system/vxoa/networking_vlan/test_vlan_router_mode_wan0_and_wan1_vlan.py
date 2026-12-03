import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_router,
    pytest.mark.networking_vlan,
    pytest.mark.TestVlanRouterModeWan0AndWan1Vlan,
    pytest.mark.skip()
]
class TestVlanRouterModeWan0AndWan1Vlan(TestCase):
    """
    vxoa-3733:VLAN_Router_Mode_wan0_and_wan1_vlan
    SP <-> wan1 and wan0(vlan) -> wan side traffic should have vlan tag
    Tested on testbed pvx100auto:
        wan0: auto-tga4 (eth1) + auto-vxa (wan0) + auto-wanem2 (eth2)
        wan1: auto-tga5 (eth1) + auto-vxa (wan1) + auto-wanem2 (eth3)
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # vxa
        self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxa')
        self.sps['mgmt_addr'] = str(self.drive_data['mgmt_ip'][1])
        self.step.genInfo("vxa sps: %s" % self.sps)
        self.spsession = ApplianceSession(self.sps)
        # tga4, tga5
        self.tgs = createSpecificTgInfos(['auto-tga', 'auto-tga5'])
        # wanem2
        self.wanemsession = createWanemCliSession(1)
        # testbed params
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # tga4 eth1: <redacted-ip>
        self.tg_dp_ip = self.tb_para['TG1_DPIP']
        # spa wan0: <redacted-ip>
        self.sp_wan = self.tb_para['SP1_APPIP']
        # wanem2 eth2: <redacted-ip>
        self.wanem_dp_ip = self.tb_para['WANEM_DPIP1']

        # tga5 eth1: <redacted-ip>
        self.tg_dp_ip1 = self.tb_para['TG12_DPIP']
        # spa wan1: <redacted-ip>
        self.sp_wan1 = self.tb_para['SP11_APPIP']
        # wanem2 eth3: <redacted-ip>
        self.wanem_dp_ip1 = self.tb_para['WANEM_DPIP2']

        # tcpdump tmp log, do NOT use word vlan in tmp file name otherwise the verify section will FAIL
        self.tg_vlan_log = '/tmp/tg_tcpdump_tmp_log.txt'
        self.wanem_vlan_log = '/tmp/wanem_tcpdump_tmp_log.txt'

        self.tg_vlan_log1 = '/tmp/tg_tcpdump_tmp_log1.txt'
        self.wanem_vlan_log1 = '/tmp/wanem_tcpdump_tmp_log1.txt'
        # how many tcpdump count you want to capture
        self.dump_cnt = 50

        # vlan config for wan0
        self.vlan_id = 100
        self.tg_vlan_ip = (lab_credentials.get('ip_1024'))
        self.sp_vlan_ip = (lab_credentials.get('ip_1023'))
        self.wanem_vlan_ip = (lab_credentials.get('ip_1022'))
        self.vlan_tag = "vlan %s" % self.vlan_id
        self.rtr_wan0 = self.__getRTRNumber(self.spsession,'wan0')

        # vlan config for wan1
        self.vlan_id1 = 101
        self.tg_vlan_ip1 = (lab_credentials.get('ip_1028'))
        self.sp_vlan_ip1 = (lab_credentials.get('ip_1027'))
        self.wanem_vlan_ip1 = (lab_credentials.get('ip_1026'))
        self.vlan_tag1 = "vlan %s" % self.vlan_id1
        self.rtr_wan1 = self.__getRTRNumber(self.spsession, 'wan1')

    def test_VlanRouterModeWan0AndWan1Vlan(self):
        # Erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        self.spsession.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # Config VLAN on tga4 eth1
        self.step.genStep("Config VLAN %s on tga4 eth1" % self.vlan_id)
        ifcfg_eth1 = "/etc/sysconfig/network-scripts/ifcfg-eth1"
        ifcfg_eth1_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth1.%s" % self.vlan_id
        output = self.tgs[0]['tgsess'].execute("cat %s" % ifcfg_eth1)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row.replace('"', ''), self.vlan_id)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.tg_vlan_ip
        rows.append("VLAN=yes")
        self.tgs[0]['tgsess'].execute("echo '%s' > %s" % ("\r".join(rows), ifcfg_eth1_vlan))
        ret = self.tgs[0]['tgsess'].execute("cat %s" % ifcfg_eth1_vlan)
        self.step.genInfo("tga4 eth1.%s: %s" % (self.vlan_id, ret))
        self.__restartInterface(self.tgs[0]['tgsess'], "ifup", "eth1.%s" % self.vlan_id)

        # Config ip route for vlan on tga4
        """
            <redacted-ip>/24 via <redacted-ip> dev eth1.100
        """
        self.step.genStep("Config ip route for vlan on tga4")
        route_src = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0/24'
        ip_route_for_vlan = '%s via %s dev eth1.%s' % (route_src, self.tg_vlan_ip, self.vlan_id)
        self.step.genStep("Add ip route on tga4: %s" % ip_route_for_vlan)
        self.tgs[0]['tgsess'].execute("ip route add %s" % ip_route_for_vlan)

        # Config VLAN on tga5 eth1
        self.step.genStep("Config VLAN %s on tga5 eth1" % self.vlan_id1)
        ifcfg_eth1 = "/etc/sysconfig/network-scripts/ifcfg-eth1"
        ifcfg_eth1_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth1.%s" % self.vlan_id1
        output = self.tgs[1]['tgsess'].execute("cat %s" % ifcfg_eth1)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row.replace('"', ''), self.vlan_id1)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.tg_vlan_ip1
        rows.append("VLAN=yes")
        self.tgs[1]['tgsess'].execute("echo '%s' > %s" % ("\r".join(rows), ifcfg_eth1_vlan))
        ret = self.tgs[1]['tgsess'].execute("cat %s" % ifcfg_eth1_vlan)
        self.step.genInfo("tga5 eth1.%s: %s" % (self.vlan_id1, ret))
        self.__restartInterface(self.tgs[1]['tgsess'], "ifup", "eth1.%s" % self.vlan_id1)

        # Config ip route for vlan on tga5
        """
            <redacted-ip>/24 via <redacted-ip> dev eth1.101
        """
        self.step.genStep("Config ip route for vlan on tga5")
        route_src = re.findall(r'.*\.', self.wanem_vlan_ip1)[0] + '0/24'
        ip_route_for_vlan = '%s via %s dev eth1.%s' % (route_src, self.tg_vlan_ip1, self.vlan_id1)
        self.step.genStep("Add ip route on tga5: %s" % ip_route_for_vlan)
        self.tgs[1]['tgsess'].execute("ip route add %s" % ip_route_for_vlan)

        # Config VLAN on spa
        """
            system router rtr1 ip <redacted-ip> /24 nexthop <redacted-ip> vlan 100
            system router rtr1 ip <redacted-ip> outbound-max-bw 4000
            system router rtr2 ip <redacted-ip> /24 nexthop <redacted-ip> vlan 101
            system router rtr2 ip <redacted-ip> outbound-max-bw 4000
        """
        self.step.genStep("Config VLAN %s on spa wan0" % self.vlan_id)
        vlan_if = "system router %s ip %s " % (self.rtr_wan0, self.sp_vlan_ip)
        self.spsession.execute("%s /24 nexthop %s vlan %s" % (vlan_if, self.wanem_vlan_ip, self.vlan_id))
        self.spsession.execute("%s outbound-max-bw 4000" % vlan_if)
        self.step.genStep("Config VLAN %s on spa wan1" % self.vlan_id1)
        vlan_if = "system router %s ip %s " % (self.rtr_wan1, self.sp_vlan_ip1)
        self.spsession.execute("%s /24 nexthop %s vlan %s" % (vlan_if, self.wanem_vlan_ip1, self.vlan_id1))
        self.spsession.execute("%s outbound-max-bw 4000" % vlan_if)

        # Config ip route for vlan on spa
        """
            <redacted-ip>/24 via <redacted-ip> dev wan0.100
            <redacted-ip>/24 via <redacted-ip> dev wan1.101
        """
        self.step.genStep("Config ip route for vlan on spa")
        applianceCliToShell(self.spsession)
        route_wan0 = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0/24'
        self.spsession.execute('ip route add %s via %s dev wan0.%s' % (route_wan0, self.sp_vlan_ip, self.vlan_id))
        route_wan1 = re.findall(r'.*\.', self.wanem_vlan_ip1)[0] + '0/24'
        self.spsession.execute('ip route add %s via %s dev wan1.%s' % (route_wan1, self.sp_vlan_ip1, self.vlan_id1))
        self.spsession.execute("ip route")
        applianceShellToCli(self.spsession)

        # Config VLAN 100 on wanem2 eth2
        self.step.genStep("Config VLAN %s on wanem2 eth2" % self.vlan_id)
        ifcfg_eth2 = "/etc/sysconfig/network-scripts/ifcfg-eth2"
        ifcfg_eth2_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth2.%s" % self.vlan_id
        output = self.wanemsession.execute("cat %s" % ifcfg_eth2)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row, self.vlan_id)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.wanem_vlan_ip
        rows.append("VLAN=yes")
        self.wanemsession.execute("echo '%s' > %s" % ('\r'.join(rows), ifcfg_eth2_vlan))
        ret = self.wanemsession.execute("cat %s" % ifcfg_eth2_vlan)
        self.step.genInfo("wanem2 eth2.%s: %s" % (self.vlan_id, ret))
        self.__restartInterface(self.wanemsession, "ifup", "eth2.%s" % self.vlan_id)

        # Config VLAN 101 on wanem2 eth3
        self.step.genStep("Config VLAN %s on wanem2 eth3" % self.vlan_id1)
        ifcfg_eth3 = "/etc/sysconfig/network-scripts/ifcfg-eth3"
        ifcfg_eth3_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth3.%s" % self.vlan_id1
        output = self.wanemsession.execute("cat %s" % ifcfg_eth3)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row.replace('"',''), self.vlan_id1)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.wanem_vlan_ip1
        rows.append("VLAN=yes")
        self.wanemsession.execute("echo '%s' > %s" % ('\r'.join(rows), ifcfg_eth3_vlan))
        ret = self.wanemsession.execute("cat %s" % ifcfg_eth3_vlan)
        self.step.genInfo("wanem2 eth3.%s: %s" % (self.vlan_id1, ret))
        self.__restartInterface(self.wanemsession, "ifup", "eth3.%s" % self.vlan_id1)

        # Config ip route for vlan on wanem2
        """
            <redacted-ip>/24 via <redacted-ip> dev eth2.100
            <redacted-ip>/24 via <redacted-ip> dev eth3.101
        """
        self.step.genStep("Config ip route for vlan on wanem1")
        route_src = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0/24'
        ip_route_for_vlan = '%s via %s dev eth2.%s' % (route_src, self.wanem_vlan_ip, self.vlan_id)
        self.step.genInfo("Add ip route on wanem2: %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route add %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route | grep via | grep eth2")
        route_src = re.findall(r'.*\.', self.wanem_vlan_ip1)[0] + '0/24'
        ip_route_for_vlan = '%s via %s dev eth3.%s' % (route_src, self.wanem_vlan_ip1, self.vlan_id1)
        self.step.genInfo("Add ip route on wanem2: %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route add %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route | grep via | grep eth3")

        # Send tagged traffic: from tga4 eth1 to wanem2 eth2.100
        self.step.genStep("Ping wanem2 eth2.%s from tga4 eth1.%s" % (self.vlan_id, self.vlan_id))
        self.tgs[0]['tgsess'].execute("ping %s -I eth1.%s > /dev/null &" % (self.wanem_vlan_ip, self.vlan_id))

        # Send tagged traffic: ping wanem2 eth3.101 from tga5 eth1.101
        self.step.genStep("Ping wanem2 eth3.%s from tga5 eth1.%s" % (self.vlan_id1, self.vlan_id1))
        self.tgs[1]['tgsess'].execute("ping %s -I eth1.%s > /dev/null &" % (self.wanem_vlan_ip1, self.vlan_id1))

        # Capture tagged traffic spa wan side
        self.step.genStep("Capture tagged traffic on wanem1 eth1")
        self.wanemsession.execute("rm -f %s" % self.wanem_vlan_log)
        self.wanemsession.execute("tcpdump -i eth2 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.wanem_vlan_log))
        self.step.genStep("Capture tagged traffic on wanem2 eth3")
        self.wanemsession.execute("rm -f %s" % self.wanem_vlan_log1)
        self.wanemsession.execute("tcpdump -i eth3 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.wanem_vlan_log1))

        # Sleep 60 seconds
        self.step.genStep("Sleep 60 seconds")
        time.sleep(60)

        # Verify wan side tag
        self.step.genStep("Verify tagged traffic on wanem2 eth2")
        wanem_log = self.wanemsession.execute("tcpdump -i eth2 -n -e -r %s" % self.wanem_vlan_log)
        time.sleep(5)
        self.step.genStep("Wan side traffic should have vlan tag")
        assert_true(self.vlan_tag in wanem_log)
        self.step.genStep("Verify tagged traffic on wanem2 eth3")
        wanem_log1 = self.wanemsession.execute("tcpdump -i eth3 -n -e -r %s" % self.wanem_vlan_log1)
        time.sleep(5)
        self.step.genStep("Wan side traffic should have vlan tag1")
        assert_true(self.vlan_tag1 in wanem_log1)

        self.step.genStep("Abort tagged traffic")
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])

    def __getRTRNumber(self, spsession, interfaceName='wan0'):
        # get the rtr1/rtr2/rtr3/... by interface name wan0/wan1/wan2/...
        rtr_ret = 'rtr1'
        response = spsession.execute('show running-config')
        rtr_config = response.split('\r\n')
        for row in rtr_config:
            if 'system router rtr' in row.strip() and 'create interface %s' % interfaceName in row.strip():
                self.step.genInfo("Matched rtr number for %s: %s" % (interfaceName, row.strip()))
                rtr_ret = re.findall(r"system router\s(\w+)", row.strip())[0]
                break
        self.step.genInfo("interfaceName: %s, RTR: %s" % (interfaceName, rtr_ret))
        return rtr_ret

    def __restartInterface(self, deviceSession, ifCommand='', interfaceName="eth1"):
        if ifCommand == '':
            res = deviceSession.execute_async("ifdown %s; ifup %s" % (interfaceName, interfaceName))
        else:
            res = deviceSession.execute_async("%s %s" % (ifCommand, interfaceName))
        while True:
            res = deviceSession.execute_completed()
            if res:
                break
            time.sleep(1)
        self.step.genInfo(res)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])

            self.step.genStep('Close tgs')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close wanem2')
            closeWanemCliSession(self.wanemsession)

            self.step.genStep("Close vxa")
            self.spsession.execute('write memory')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)