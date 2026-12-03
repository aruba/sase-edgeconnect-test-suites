import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_bridge,
    pytest.mark.networking_vlan,
    pytest.mark.TestVlanBridgeModeBvi0Vlan
]
class TestVlanBridgeModeBvi0Vlan(TestCase):
    """
    vxoa-3692:VLAN_Bridge_Mode_bvi0_vlan
    SP <-> bvi0 (vlan) -> wan side traffic should have vlan tag
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxc')
        self.spsession = ApplianceSession(self.sps)
        self.tgs = createSpecificTgInfos(['auto-tgc'])
        self.wanemsession = createWanemCliSession(0)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_dp_ip = self.tb_para['TG3_DPIP']
        self.sp_wan = self.tb_para['SP3_APPIP']
        self.wanem_dp_ip = self.tb_para['WANEM_DPIP4']
        # vlan config
        self.vlan_id = 33
        self.vlan_tag = "vlan %s" % self.vlan_id
        self.tg_vlan_ip = (lab_credentials.get('ip_0816'))
        self.sp_vlan_ip = (lab_credentials.get('ip_0815'))
        self.wanem_vlan_ip = (lab_credentials.get('ip_0814'))
        # tcpdump tmp log, do NOT use word vlan in tmp file name otherwise the verify section will FAIL
        self.tg_vlan_log = '/tmp/tg_tcpdump_tmp_log.txt'
        self.wanem_vlan_log = '/tmp/wanem_tcpdump_tmp_log.txt'
        # how many tcpdump count you want to capture
        self.dump_cnt = 10

    def test_VlanBridgeModeBvi0Vlan(self):
        # Erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        self.spsession.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # Config VLAN on tg
        self.step.genStep("Config VLAN %s on tg eth1" % self.vlan_id)
        ifcfg_eth1 = "/etc/sysconfig/network-scripts/ifcfg-eth1"
        ifcfg_eth1_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth1.%s" % self.vlan_id
        output = self.tgs[0]['tgsess'].execute("cat %s" % ifcfg_eth1)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row, self.vlan_id)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.tg_vlan_ip
        rows.append("VLAN=yes")
        self.tgs[0]['tgsess'].execute("echo '%s' > %s" % ("\r".join(rows), ifcfg_eth1_vlan))
        ret = self.tgs[0]['tgsess'].execute("cat %s" % ifcfg_eth1_vlan)
        self.step.genInfo("tga eth1.%s: %s" % (self.vlan_id, ret))
        self.__restartInterface(self.tgs[0]['tgsess'], "ifup", "eth1.%s" % self.vlan_id)

        # Config ip route for vlan on tgc
        """
            <redacted-ip>/24 via <redacted-ip> dev eth1.33
        """
        self.step.genStep("Config ip route for vlan on tgc")
        route_src = re.findall(r'.*\.', self.tg_vlan_ip)[0] + '0/24'
        ip_route_for_vlan = '%s via %s dev eth1.%s' % (route_src, self.tg_vlan_ip, self.vlan_id)
        self.step.genInfo("Add ip route on tgc: %s" % ip_route_for_vlan)
        self.tgs[0]['tgsess'].execute("ip route add %s" % ip_route_for_vlan)
        self.tgs[0]['tgsess'].execute("ip route | grep via | grep eth1")

        # Config VLAN on spc
        self.step.genStep("Config VLAN %s on spc bvi0" % self.vlan_id)
        vlan_if = "interface bvi0.%s" % self.vlan_id
        self.spsession.execute("%s ip address %s /24 nexthop %s" % (vlan_if, self.sp_vlan_ip, self.wanem_vlan_ip))
        self.spsession.execute("%s outbound-max-bw 4000" % vlan_if)

        # Config ip route for vlan on spc
        """
            <redacted-ip>/24 via <redacted-ip> dev bvi0.33
        """
        self.step.genStep("Config ip route for vlan on spc")
        applianceCliToShell(self.spsession)
        route_src = re.findall(r'.*\.', self.sp_vlan_ip)[0] + '0/24'
        ip_route_for_vlan = '%s via %s dev bvi0.%s' % (route_src, self.sp_vlan_ip, self.vlan_id)
        self.step.genInfo("Add ip route on spc: %s" % ip_route_for_vlan)
        self.spsession.execute("ip route add %s" % ip_route_for_vlan)
        self.spsession.execute("ip route")
        applianceShellToCli(self.spsession)

        # Config VLAN on wanem1
        self.step.genStep("Config VLAN %s on wanem1 eth4" % self.vlan_id)
        ifcfg_eth4 = "/etc/sysconfig/network-scripts/ifcfg-eth4"
        ifcfg_eth4_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth4.%s" % self.vlan_id
        output = self.wanemsession.execute("cat %s" % ifcfg_eth4)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row, self.vlan_id)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.wanem_vlan_ip
        rows.append("VLAN=yes")
        self.wanemsession.execute("echo '%s' > %s" % ('\r'.join(rows), ifcfg_eth4_vlan))
        ret = self.wanemsession.execute("cat %s" % ifcfg_eth4_vlan)
        self.step.genInfo("wanem1 eth4.%s: %s" % (self.vlan_id, ret))
        self.__restartInterface(self.wanemsession, "ifup", "eth4.%s" % self.vlan_id)

        # Config ip route for vlan on wanem1
        """
            <redacted-ip>/24 via <redacted-ip> dev eth4.33
        """
        self.step.genStep("Config ip route for vlan on wanem1")
        route_src = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0/24'
        ip_route_for_vlan = '%s via %s dev eth4.%s' % (route_src, self.wanem_vlan_ip, self.vlan_id)
        self.step.genInfo("Add ip route on wanem1: %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route add %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route | grep via | grep eth4")

        # Send tagged traffic from tga eth1.33 to wanem1 eth4.33
        self.step.genStep("Ping from tga eth1.%s to wanem1 eth4.%s" % (self.vlan_id, self.vlan_id))
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.wanem_vlan_ip)

        # Capture tagged traffic on spa lan side
        self.step.genStep("Capture tagged traffic on tga eth1")
        self.tgs[0]['tgsess'].execute("rm -f %s" % self.tg_vlan_log)
        self.tgs[0]['tgsess'].execute("tcpdump -i eth1 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.tg_vlan_log))
        # Capture tagged traffic spa wan side
        self.step.genStep("Capture tagged traffic on wanem1 eth4")
        self.wanemsession.execute("rm -f %s" % self.wanem_vlan_log)
        self.wanemsession.execute("tcpdump -i eth4 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.wanem_vlan_log))
        # Sleep 30 seconds
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        # Verify lan side tag
        self.step.genStep("Verify tagged traffic on tga")
        tg_log = self.tgs[0]['tgsess'].execute("tcpdump -i eth1 -n -e -r %s" % self.tg_vlan_log)
        time.sleep(5)
        self.step.genStep("Lan side traffic should have lan vlan tag")
        assert_true(self.vlan_tag in tg_log)
        # Verify wan side tag
        self.step.genStep("Verify tagged traffic on wanem1")
        wanem_log = self.wanemsession.execute("tcpdump -i eth4 -n -e -r %s" % self.wanem_vlan_log)
        time.sleep(5)
        self.step.genStep("Wan side traffic should have wan vlan tag")
        assert_true(self.vlan_tag in wanem_log)

        self.step.genStep("Abort tagged traffic")
        pingAbort(self.tgs[0])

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

            self.step.genStep('Close tg')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close wanem1')
            closeWanemCliSession(self.wanemsession)

            self.step.genStep("Restore interfaces")
            self.spsession.execute("no interface bvi0.%s" % self.vlan_id)
            self.spsession.execute('write memory')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)