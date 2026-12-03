import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_inline_router,
    pytest.mark.networking_vlan,
    pytest.mark.TestVlanILRMLanVlanWanVlan
]
class TestVlanILRMLanVlanWanVlan(TestCase):
    """
    vxoa-3690:VLAN_ILRM_lan_vlan_wan_vlan
    lan (vlan) <-> SP <-> wan (vlan) -> wan side traffic should have wan side vlan tag
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxd')
        self.spsession = ApplianceSession(self.sps)
        self.tgs = createSpecificTgInfos(['auto-tgd'])
        self.wanemsession = createWanemCliSession(0)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_dp_ip = self.tb_para['TG4_DPIP']
        self.sp_wan = self.tb_para['SP4_APPIP']
        self.wanem_dp_ip = self.tb_para['WANEM_DPIP6']
        # vlan config
        self.lan_vlan_id = 33
        self.lan_vlan_tag = "vlan %s" % self.lan_vlan_id
        self.tg_vlan_ip = (lab_credentials.get('ip_0816'))
        self.sp_lan_vlan_ip = (lab_credentials.get('ip_0815'))
        self.wan_vlan_id = 44
        self.wan_vlan_tag = "vlan %s" % self.wan_vlan_id
        self.sp_wan_vlan_ip = (lab_credentials.get('ip_0819'))
        self.wanem_vlan_ip = (lab_credentials.get('ip_0818'))
        # tcpdump tmp log, do NOT use word vlan in tmp file name otherwise the verify section will FAIL
        self.tg_vlan_log = '/tmp/tg_tcpdump_tmp_log.txt'
        self.wanem_vlan_log = '/tmp/wanem_tcpdump_tmp_log.txt'
        # how many tcpdump count you want to capture
        self.dump_cnt = 10
        self.rtr_lan0 = self.__getInlineRouterNumber(self.spsession,'lan0')
        self.rtr_wan0 = self.__getInlineRouterNumber(self.spsession,'wan0')

    def test_VlanILRMLanVlanWanVlan(self):
        # Erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        self.spsession.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # Config VLAN on tgd
        self.step.genStep("Config VLAN %s on tgd eth1" % self.lan_vlan_id)
        ifcfg_eth1 = "/etc/sysconfig/network-scripts/ifcfg-eth1"
        ifcfg_eth1_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth1.%s" % self.lan_vlan_id
        self.tgs[0]['tgsess'].execute("rm -f %s" % ifcfg_eth1_vlan)
        output = self.tgs[0]['tgsess'].execute("cat %s" % ifcfg_eth1)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "GATEWAY=" in row.upper():
                rows[j] = "%s.%s" % (row, self.sp_lan_vlan_ip)
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row, self.lan_vlan_id)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.tg_vlan_ip
        rows.append("VLAN=yes")
        self.tgs[0]['tgsess'].execute("echo '%s' > %s" % ("\r".join(rows), ifcfg_eth1_vlan))
        ret = self.tgs[0]['tgsess'].execute("cat %s" % ifcfg_eth1_vlan)
        self.step.genInfo("tga eth1.%s: %s" % (self.lan_vlan_id, ret))
        self.__restartInterface(self.tgs[0]['tgsess'], "ifup", "eth1.%s" % self.lan_vlan_id)
        self.tgs[0]['tgsess'].execute("ifconfig")

        # Config ip route for vlan on tgd
        """
            <redacted-ip>/24 via <redacted-ip> dev eth1.33
        """
        self.step.genStep("Config ip route for vlan on tgd")
        route_src = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0/24'
        self.__removeIPRoute(self.tgs[0]['tgsess'], route_src)
        self.__removeIPRoute(self.tgs[0]['tgsess'], 'default')
        ip_route_for_vlan = 'default via %s dev eth1.%s' % (self.sp_lan_vlan_ip, self.lan_vlan_id)
        self.step.genStep("Add ip route on tgd: %s" % ip_route_for_vlan)
        self.tgs[0]['tgsess'].execute("ip route add %s" % ip_route_for_vlan)
        self.tgs[0]['tgsess'].execute("ip route | grep via | grep eth1")

        # Config VLAN on spd
        self.step.genStep("Config VLAN %s on spd lan0 side" % self.lan_vlan_id)
        vlan_if = "system router %s ip %s " % (self.rtr_lan0, self.sp_lan_vlan_ip)
        self.spsession.execute(("%s /24 nexthop 0.0.0.0 vlan %s") % (vlan_if, self.lan_vlan_id))
        self.spsession.execute("%s outbound-max-bw 4000" % vlan_if)
        self.step.genStep("Config VLAN %s on spd wan0 side" % self.wan_vlan_id)
        vlan_if = "system router %s ip %s " % (self.rtr_wan0,self.sp_wan_vlan_ip)
        self.spsession.execute("%s /24 nexthop %s vlan %s" % (vlan_if, self.wanem_vlan_ip, self.wan_vlan_id))
        self.spsession.execute("%s outbound-max-bw 4000" % vlan_if)

        # Config ip route for vlan on spd
        """
            <redacted-ip>/24 via <redacted-ip> dev lan0.33
            <redacted-ip>/24 via <redacted-ip> dev wan0.44
        """
        self.step.genStep("Config ip route for vlan on spd")
        route_lan = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0/24'
        route_wan = re.findall(r'.*\.', self.tg_vlan_ip)[0] + '0/24'
        # remove exist ip route
        self.__removeIPRoute(self.spsession, route_lan, 1)
        self.__removeIPRoute(self.spsession, route_wan, 1)
        # add new ip route
        cmds = [
            'ip route add %s via %s dev lan0.%s' % (route_lan, self.sp_lan_vlan_ip, self.lan_vlan_id),
            'ip route add %s via %s dev wan0.%s' % (route_wan, self.sp_wan_vlan_ip, self.wan_vlan_id)
        ]
        applianceCliToShell(self.spsession)
        list(map(lambda x: self.spsession.execute(x), cmds))
        self.spsession.execute("ip route")
        applianceShellToCli(self.spsession)

        # Config VLAN on wanem1 eth6
        self.step.genStep("Config VLAN %s on wanem1 eth6" % self.wan_vlan_id)
        ifcfg_eth6 = "/etc/sysconfig/network-scripts/ifcfg-eth6"
        ifcfg_eth6_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth6.%s" % self.wan_vlan_id
        self.wanemsession.execute("rm -f %s" % ifcfg_eth6_vlan)
        output = self.wanemsession.execute("cat %s" % ifcfg_eth6)
        wan_rows = output.split("\r\n")
        for j, row in enumerate(wan_rows):
            if "DEVICE=" in row.upper():
                wan_rows[j] = "%s.%s" % (row, self.wan_vlan_id)
            if "IPADDR=" in row.upper():
                wan_rows[j] = "IPADDR=%s" % self.wanem_vlan_ip
        wan_rows.append("VLAN=yes")
        self.wanemsession.execute("echo '%s' > %s" % ('\r'.join(wan_rows), ifcfg_eth6_vlan))
        ret = self.wanemsession.execute("cat %s" % ifcfg_eth6_vlan)
        self.step.genInfo("wanem1 eth6.%s: %s" % (self.wan_vlan_id, ret))
        self.__restartInterface(self.wanemsession, "ifup", "eth6.%s" % self.wan_vlan_id)
        self.wanemsession.execute("ifconfig")

        # Config ip route for vlan on wanem1
        """
            <redacted-ip>/24 via <redacted-ip> dev eth6.44
        """
        self.step.genStep("Config ip route for vlan on wanem1")
        route_src = re.findall(r'.*\.', self.tg_vlan_ip)[0] + '0/24'
        self.__removeIPRoute(self.wanemsession, route_src)
        ip_route_for_vlan = '%s via %s dev eth6.%s' % (route_src, self.sp_wan_vlan_ip, self.wan_vlan_id)
        self.step.genStep("Add ip route on wanem1: %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route add %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route | grep via | grep eth6")

        # Send tagged traffic from tgd eth1.33 to wanem1 eth6.44
        self.step.genStep("Ping from tgd eth1.%s to wanem1 eth6.%s" % (self.lan_vlan_id, self.wan_vlan_id))
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.wanem_vlan_ip)

        # Capture tagged traffic on spd lan side
        self.step.genStep("Capture tagged traffic on tgd eth1")
        self.tgs[0]['tgsess'].execute("rm -f %s" % self.tg_vlan_log)
        self.tgs[0]['tgsess'].execute("tcpdump -i eth1 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.tg_vlan_log))
        # Capture tagged traffic spd wan side
        self.step.genStep("Capture tagged traffic on wanem1 eth6")
        self.wanemsession.execute("rm -f %s" % self.wanem_vlan_log)
        self.wanemsession.execute("tcpdump -i eth6 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.wanem_vlan_log))
        # Sleep 30 seconds
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        # Verify lan side tag
        self.step.genStep("Verify tagged traffic on tga")
        tg_log = self.tgs[0]['tgsess'].execute("tcpdump -i eth1 -n -e -r %s" % self.tg_vlan_log)
        time.sleep(5)
        self.step.genStep("Lan side traffic should have lan vlan tag")
        assert_true(self.lan_vlan_tag in tg_log)
        # Verify wan side tag
        self.step.genStep("Verify tagged traffic on wanem1")
        wanem_log = self.wanemsession.execute("tcpdump -i eth6 -n -e -r %s" % self.wanem_vlan_log)
        time.sleep(5)
        self.step.genStep("Wan side traffic should have wan vlan tag")
        assert_true(self.wan_vlan_tag in wanem_log)

        self.step.genStep("Abort tagged traffic")
        pingAbort(self.tgs[0])

    def __removeIPRoute(self, sess, ip_route, exp=0):
        self.step.genStep("Remove ip route for %s" % ip_route)
        # special switch from appliance cli to shell
        if exp == 1:
            applianceCliToShell(sess)
        # remove exist ip route
        output = sess.execute("ip route | grep %s" % ip_route)
        self.step.genInfo("output: %s" % str(output))
        if output:
            rows = output.split('\r\n')
            if len(rows) >= 1:
                for row in rows:
                    sess.execute("ip route del %s" % row)
        # special switch from shell to appliance cli
        if exp == 1:
            applianceShellToCli(sess)

    def __getInlineRouterNumber(self, spsession, interfaceName='lan0'):
        # get the rtr1/rtr2/rtr3/... by interface name lan0/wan0/lan1/wan1/...
        rtr_ret = 1
        response = spsession.execute('show running-config')
        rtr_config = response.split('\r\n')
        for row in rtr_config:
            if 'system router rtr' in row.strip() and 'create interface %s' % interfaceName in row.strip():
                self.step.genInfo("Matched rtr number for %s: %s" % (interfaceName, row.strip()))
                rtr_ret = re.findall(r"system router\s(\w+)", row.strip())[0]
                break
        return rtr_ret

    def __restartInterface(self, deviceSession, ifCommand, interfaceName="eth1"):
        if ifCommand=='':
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

            self.step.genStep("Remove VLAN from tga eth1")
            self.__restartInterface(self.tgs[0]['tgsess'], "ifdown", "eth1.%s" % self.lan_vlan_id)
            time.sleep(5)
            self.step.genStep('Close tg')
            clearAllTgInfos(self.tgs)

            self.step.genStep("Remove VLAN from wanem1 eth6")
            self.__restartInterface(self.wanemsession, "ifdown", "eth6.%s" % self.wan_vlan_id)
            time.sleep(5)
            self.step.genStep('Close wanem1')
            closeWanemCliSession(self.wanemsession)

            self.step.genStep("Remove vlan ip route on spd")
            route_lan = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0 /24'
            route_wan = re.findall(r'.*\.', self.tg_vlan_ip)[0] + '0 /24'
            cmds = [
                'no ip route %s %s' % (route_wan, self.sp_lan_vlan_ip),
                'no ip route %s %s' % (route_lan, self.sp_wan_vlan_ip)
            ]
            self.step.genInfo('cmds: %s' % str(cmds))
            list(map(lambda x: self.spsession.execute(x), cmds))

            self.step.genStep("Restore interfaces on spd")
            list(map(lambda x: self.spsession.execute('no system router rtr%s' % x), list(range(1, 5))))
            cmds = [x for x in self.sps['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: self.spsession.execute(x), cmds))
            self.spsession.execute('write memory')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)