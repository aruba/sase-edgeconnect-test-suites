import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.FIPS_Regression,
    pytest.mark.fips_l2,
    pytest.mark.l2_fips3
]
class TestVlanILRMLanNoVlanWanVlan(TestCase):
    """
    vxoa-3689:VLAN_ILRM_lan_no_vlan_wan_vlan
    lan (no vlan) <-> SP <-> wan (vlan) -> wan side traffic should have vlan tag
    author: mchavda
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxd')
        # self.spsession = ApplianceSession(self.sps)
        # self.tgs = createSpecificTgInfos(['auto-tgd'])
        self.sps = ApMgmGlobals.getApplianceByIndex('fips3a-ecxs')
        self.spsession = ApplianceSession(self.sps)
        self.tgs = createSpecificTgInfos(['fips3-tga'])
        self.wanemsession = createWanemCliSession(0)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # self.tg_dp_ip = self.tb_para['TG4_DPIP']
        # self.sp_wan = self.tb_para['SP4_APPIP']
        # self.wanem_dp_ip = self.tb_para['WANEM_DPIP6']
        self.tg_dp_ip = self.tb_para['tga-eth1']
        self.sp_wan = self.tb_para['SP1_APPIP']
        self.wanem_dp_ip = self.tb_para['WANEM_DPIP1']
        # vlan config
        self.vlan_id = 33
        self.vlan_tag = "vlan %s" % self.vlan_id
        # self.sp_vlan_ip = '<redacted-ip>'
        # self.wanem_vlan_ip = '<redacted-ip>'
        self.sp_vlan_ip = (lab_credentials.get('ip_0994'))
        self.wanem_vlan_ip = (lab_credentials.get('ip_0993'))
        # vlan tmp log
        self.tg_vlan_log = '/tmp/tg_tcpdump_tmp_log.txt'
        self.wanem_vlan_log = '/tmp/wanem_tcpdump_tmp_log.txt'
        # how many tcpdump count you want to capture
        self.dump_cnt = 10
        self.rtr_wan0 = self.__getInlineRouterNumber(self.spsession,'wan0')
        self.skip_errors = True

    def test_VlanILRMLanNoVlanWanVlan(self):
        # Erase system network memory
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        self.spsession.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        # Config VLAN on spd wan0
        self.step.genStep("Config VLAN on spd wan0")
        vlan_if = "system router %s ip %s " % (self.rtr_wan0, self.sp_vlan_ip)
        self.spsession.execute("%s /24 nexthop %s vlan %s" % (vlan_if, self.wanem_vlan_ip, self.vlan_id))
        self.spsession.execute("%s outbound-max-bw 4000" % vlan_if)

        # Config VLAN on wanem1 eth1
        self.step.genStep("Config VLAN on wanem1 eth1")
        ifcfg_eth1 = "/etc/sysconfig/network-scripts/ifcfg-eth1"
        ifcfg_eth1_vlan = "/etc/sysconfig/network-scripts/ifcfg-eth1.%s" % self.vlan_id
        output = self.wanemsession.execute("cat %s" % ifcfg_eth1)
        rows = output.split("\r\n")
        for j, row in enumerate(rows):
            if "DEVICE=" in row.upper():
                rows[j] = "%s.%s" % (row, self.vlan_id)
            if "IPADDR=" in row.upper():
                rows[j] = "IPADDR=%s" % self.wanem_vlan_ip
        rows.append("VLAN=yes")
        self.wanemsession.execute("echo '%s' > %s" % ('\r'.join(rows), ifcfg_eth1_vlan))
        ret = self.wanemsession.execute("cat %s" % ifcfg_eth1_vlan)
        self.step.genInfo("wanem1 eth1.%s: %s" % (self.vlan_id, ret))
        self.__restartInterface(self.wanemsession, "ifup", "eth1.%s" % self.vlan_id)

        # Config ip route for vlan on tgd
        self.step.genStep("Config ip route for vlan on tgd")
        route_src = re.findall(r'.*\.', self.wanem_vlan_ip)[0] + '0/24'
        output = self.tgs[0]['tgsess'].execute("ip route | grep via | grep eth1")
        rows = output.split('\r\n')
        ip_route_for_vlan = None
        for row in rows:
            ip_route_for_vlan = '%s via %s' % (route_src, row.strip().split('via')[1])
            break
        if ip_route_for_vlan:
            self.step.genStep("Add ip route on tgd: %s" % ip_route_for_vlan)
            self.tgs[0]['tgsess'].execute("ip route add %s" % ip_route_for_vlan)

        # Config ip route for vlan on wanem1
        self.step.genStep("Config ip route for vlan on wanem1")
        route_src = re.findall(r'.*\.', self.tg_dp_ip)[0] + '0/24'
        self.__removeIPRoute(self.wanemsession, route_src)
        output = self.wanemsession.execute("ip route | grep via | grep eth1")
        rows = output.split('\r\n')
        for row in rows:
            if row.strip().startswith(route_src):
                self.wanemsession.execute("ip route del %s" % row)
        ip_route_for_vlan = '%s via %s dev eth1.%s' % (route_src, self.sp_vlan_ip, self.vlan_id)
        self.step.genStep("Add ip route on wanem1: %s" % ip_route_for_vlan)
        self.wanemsession.execute("ip route add %s" % ip_route_for_vlan)

        # Send tagged traffic from tgd eth1.33 to wanem1 eth1.33
        self.step.genStep("Send tagged traffic: ping wanem1 eth1.%s from tgd eth1" % self.vlan_id)
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.wanem_vlan_ip)

        # Capture tagged traffic on spd lan side
        self.step.genStep("Capture tagged traffic on tgd eth1")
        self.tgs[0]['tgsess'].execute("rm -f %s" % self.tg_vlan_log)
        self.tgs[0]['tgsess'].execute("tcpdump -i eth1 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.tg_vlan_log))
        # Capture tagged traffic spa wan side
        self.step.genStep("Capture tagged traffic on wanem1 eth1")
        self.wanemsession.execute("rm -f %s" % self.wanem_vlan_log)
        self.wanemsession.execute("tcpdump -i eth1 icmp -n -e -c %s -w %s &" % (self.dump_cnt, self.wanem_vlan_log))
        # Sleep 30 seconds
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        # Verify lan side tag
        self.step.genStep("Verify tagged traffic on tgd")
        tg_log = self.tgs[0]['tgsess'].execute("tcpdump -i eth1 -n -e -r %s" % self.tg_vlan_log)
        time.sleep(5)
        self.step.genStep("Lan side traffic should not have vlan tag")
        assert_false(self.vlan_tag in tg_log)
        # Verify wan side tag
        self.step.genStep("Verify tagged traffic on wanem1")
        wanem_log = self.wanemsession.execute("tcpdump -i eth1 -n -e -r %s" % self.wanem_vlan_log)
        time.sleep(5)
        self.step.genStep("Wan side traffic should have vlan tag")
        assert_true(self.vlan_tag in wanem_log)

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

            self.step.genStep("ifdown VLAN from tgd eth1")
            self.__restartInterface(self.tgs[0]['tgsess'], "ifdown", "eth1.%s" % self.vlan_id)
            time.sleep(5)
            self.step.genStep('Close tgd')
            clearAllTgInfos(self.tgs)

            self.step.genStep("ifdown VLAN from wanem1 eth1")
            self.__restartInterface(self.wanemsession, "ifdown", "eth1.%s" % self.vlan_id)
            time.sleep(5)
            self.step.genStep('Close wanem1')
            closeWanemCliSession(self.wanemsession)

            self.step.genStep("Restore interfaces on spd")
            list(map(lambda x: self.spsession.execute('no system router rtr%s' % x), list(range(1, 5))))
            cmds = [x for x in self.sps['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: self.spsession.execute(x), cmds))
            self.spsession.execute('write memory')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)