import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestConfigHardenOnPPPoEInterfaceAndCheckWanToLanTraffic
]
class TestConfigHardenOnPPPoEInterfaceAndCheckWanToLanTraffic(FlowsHelpers, TestCase):
    """
    vxoa-4583:Configure Harden on PPPoE interface and check the wan to lan traffic

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxa','autop-vxb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['autop-rtrA']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # TGs
        self.tgs_name = ['autop-tga', 'autop-tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxa_wan0 = self.tb_params['vxa-wan0-ip']
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        self.vxb_wan1 = self.tb_params['vxb-wan1-ip']
        self.tga_eth1 = self.tb_params['tga-eth1']
        self.tgb_eth1 = self.tb_params['tgb1-eth1']
        # PPPoE settings
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan0'
        self.pppoe_rtr = 'rtr3'
        self.pppoe_user = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxa_wan0]
        ]
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        # pppoe ip and state
        self.pppoe_ip = ''
        self.pppoe_state = ''
        # tunnel names
        self.tunnel_names = ['a2b', 'b2a']
        # ports
        self.ports = ['0']

    def test_ConfigHardenOnPPPoEInterfaceAndCheckWanToLanTraffic(self):
        self.step.genStep("Config PPPoE on %s" % self.vrs_name[0])
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Config PPPoE on %s on %s" % (self.pppoe_if, self.sp_name[0]))
        cmd_x = 'interface %s virtual pppoe' % self.pppoe_name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd)
        cmd_z = 'etherdev %s' % self.pppoe_if
        self.spsessions[0].execute('no %s' % cmd_x, timeout=90)
        time.sleep(10)
        self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
        time.sleep(10)

        self.step.genStep("Add a pppoe interface to the deployment page on %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
        self.spsessions[0].execute('system router %s create interface %s wan' % (self.pppoe_rtr, self.pppoe_name))
        self.spsessions[0].execute('system router %s pppoe %s inbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s outbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (self.pppoe_rtr, self.pppoe_id))

        self.step.genStep("Remove wan0 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr2')

        self.step.genStep("Sleep 90 seconds for getting ip address for PPPoE %s" % self.pppoe_name)
        time.sleep(90)

        self.__verifyPPPoEStateAndIP()

        self.__updateVRRoute(0, 'ppp0', self.pppoe_ip)

        self.step.genStep("Enable Subnet Sharing")
        self.__configSubnetSharing()

        self.step.genStep("Config Tunnels")
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            [self.tunnel_names[0], self.pppoe_ip, self.vxb_wan0, 0],
            [self.tunnel_names[1], self.vxb_wan0, self.pppoe_ip, 1]
        ]
        self.exp_tn = [1, 1]
        self.__configTunnels()

        self.step.genStep("Config route policies")
        self.spsessions[0].execute('route-map map1 10 comment ""')
        self.spsessions[0].execute(('route-map map1 10 match matchstr dst_ip:' + lab_credentials.get('ip_1174') + '/24'))
        self.spsessions[0].execute('route-map map1 10 set tunnel a2b if-down pass-through')
        self.spsessions[1].execute('route-map map1 10 comment ""')
        self.spsessions[1].execute(('route-map map1 10 match matchstr dst_ip:' + lab_credentials.get('ip_1169') + '/24'))
        self.spsessions[1].execute('route-map map1 10 set tunnel b2a if-down pass-through')

        self.step.genStep("Send and verify before enable harden")
        self.__sendAndVerifyFlow(harden_enable=0)

        self.step.genStep("Enable Harden on PPPoE interface")
        self.spsessions[0].execute('system router %s pppoe %s security-mode 1' % (self.pppoe_rtr, self.pppoe_id))

        self.step.genStep("Send and verify after enable harden")
        self.__sendAndVerifyFlow(harden_enable=1)

        self.step.genStep("Disable Harden on PPPoE interface")
        self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (self.pppoe_rtr, self.pppoe_id))

        self.step.genStep("Send and verify after disable harden")
        self.__sendAndVerifyFlow(harden_enable=0)

    def __verifyPPPoEStateAndIP(self, loops=10, interval=15):
        self.step.genStep("Loop %d times to get PPPoE ip address" % loops)
        output = ''
        self.pppoe_state = 'DOWN'
        self.pppoe_ip = ''
        for num in range(0, loops):
            output = self.spsessions[0].execute('show interfaces %s' % self.pppoe_name, timeout=60)
            ppp_up = re.findall(r'Link up:\s*(\w+)', output, re.M)[0]
            self.step.genInfo("Loop: %d, state: %s" % (num + 1, ppp_up))
            if ppp_up == 'yes':
                self.pppoe_state = 'UP'
                self.pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', output, re.M)[0]
                break
            self.step.genInfo("Sleep %d seconds and try again" % interval)
            time.sleep(interval)
        self.step.genInfo(output)

        self.step.genStep("Verify PPPoE %s state: %s" % (self.pppoe_name, self.pppoe_state))
        assert_equal(self.pppoe_state, 'UP')

        self.step.genStep("Verify PPPoE %s ip address not empty: %s" % (self.pppoe_name, self.pppoe_ip))
        assert_true(self.pppoe_ip != '')

        self.step.genStep("Check if reboot required in teardown")
        if self.pppoe_state == 'UP' and self.pppoe_ip != '':
            self.reboot_required = 0

    def __updateVRRoute(self, vr_id, nx_hp_if, nx_hp_ip):
        self.step.genStep('Update ip route for autop-tga on autop-rtrA to point to %s:%s' % (nx_hp_if, nx_hp_ip))
        tga_route = re.findall(r'.*\.', self.tga_eth1)[0] + '0'

        ret1 = self.vrs[vr_id]['vr_sess'].execute("sh run | in ip route %s" % tga_route)
        self.step.genStep("Get ip route for autop-tga on autop-rtrA: %s" % ret1)

        self.vrs[vr_id]['vr_sess'].execute(" ")
        self.vrs[vr_id]['vr_sess'].execute("conf t")
        cmds = ret1.split('\r\n')
        for i, row in enumerate(cmds):
            self.vrs[vr_id]['vr_sess'].execute("no %s" % row)
        self.vrs[vr_id]['vr_sess'].execute(("ip route %s 255.255.255.0 %s") % (tga_route, nx_hp_ip))
        self.vrs[vr_id]['vr_sess'].execute("end")
        self.vrs[vr_id]['vr_sess'].execute("write mem")

        self.step.genStep("Sleep 10 seconds")
        time.sleep(10)

        ret2 = self.vrs[vr_id]['vr_sess'].execute("sh run | in ip route %s" % tga_route)
        self.step.genStep("Get ip route for autop-tga on autop-rtrA: %s" % ret2)

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        self.__verifyTunnelUp()

    def __verifyTunnelUp(self):
        # Verify tunnels are created and up/active
        self.verifyTunnelsUpCount(self.spsessions, 1, loops=30, interval=15, passthroughinclude=False)
        # for sp, sess in enumerate(self.spsessions):
        #     self.step.genStep("Check tunnels on appliance %s" % self.sp_name[sp])
        #     count = 0
        #     for j in range(10):
        #         response = sess.execute("show tunnel summary")
        #         count = response.count("Up - Active")
        #         self.step.genInfo("%s tunnels are created and up/active." % count)
        #         if count == self.exp_tn[sp]:
        #             break
        #         time.sleep(10)
        #     self.step.genInfo("Verify tunnels count %s is the same as expected: %s" % (self.exp_tn[sp], count))
        #     assert_equal(count, self.exp_tn[sp])

    def __abortFlow(self):
        self.step.genStep("Stop exist traffic.")
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])

        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Verify 0 ping flow")
        self.__verifyFlowCount(0)

    def __sendAndVerifyFlow(self, harden_enable=0):
        self.__abortFlow()

        self.step.genStep("Ping out from appliance, it should get response from peer.")
        self.step.genStep('Send traffic from %s to %s with ping' % (self.tgs_name[0], self.tgs_name[1]))
        pinging(self.tgs[0], self.tgs[1])

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

        self.step.genStep("Verify 1 ping flow")
        self.__verifyFlowCount(1)

        self.__abortFlow()

        self.step.genStep("Reverse to test again")

        self.step.genStep('Send traffic from %s to %s with ping' % (self.tgs_name[1], self.tgs_name[0]))
        pinging(self.tgs[1], self.tgs[0])

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

        if harden_enable==1:
            self.step.genStep("Ping appliance wan interface from outside, it should be blocked.")
            self.step.genStep("Verify 0 ping flow")
            self.__verifyFlowCount(0, reversed=1)
            self.__verifyDrop()
        else:
            self.step.genStep("Ping appliance wan interface from outside, it should work normally")
            self.step.genStep("Verify 1 ping flow")
            self.__verifyFlowCount(1, reversed=1)

        self.__abortFlow()

    def __verifyFlowCount(self, expected=0, reversed=0):
        flows = self.getFlows([3, 9, 16, 27], other_app='no', ports=self.ports)
        self.step.genStep("Get Flows: %s" % flows)
        flow_cnt = 0
        for flow in flows:
            if flow[0] == 'icmp':
                if reversed== 0 and flow[1] == self.tga_eth1 and flow[2] == self.tgb_eth1:
                    flow_cnt += 1
                elif reversed== 1 and flow[1] == self.tgb_eth1 and flow[2] == self.tga_eth1:
                    flow_cnt += 1
        assert_equal(flow_cnt, expected)

    def __verifyDrop(self):
        self.step.genStep("Verify WAN harden/SFW drop is incrementing with cli 'tunbug l0'")
        self.harden_drop = [0, 0]
        ret1 = self.spsessions[0].execute('tunbug l0')
        drop1 = re.findall(r'SFW drop\s{15}:.*?(\w+)', ret1, re.M)
        if drop1:
            self.harden_drop[0] = drop1[0]
            self.step.genStep("WAN harden/SFW drop(1): %s" % drop1[0])

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        ret2 = self.spsessions[0].execute('tunbug l0')
        drop2 = re.findall(r'SFW drop\s{15}:.*?(\w+)', ret2, re.M)
        if drop2:
            self.harden_drop[1] = drop2[0]
            self.step.genStep("WAN harden/SFW drop(2): %s" % drop2[0])

        self.step.genStep("Verify WAN harden/SFW drop is incrementing: drop2 >= drop1")
        assert_true(int(self.harden_drop[1]) >= int(self.harden_drop[0]))

    def __rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('wr m')
        self.spsessions[sp].execute('reboot')
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 45 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(45)
        self.step.genStep("Regain appliance %s session" % self.sp_name[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            self.spsessions[0].execute('active-flows reset-all')

            self.__updateVRRoute(0, 'wan0', self.vxa_wan0)

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)

            self.step.genStep("Remove PPPoE interfaces")
            self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
            self.spsessions[0].execute('no interface %s virtual pppoe' % self.pppoe_name, timeout=90)
            self.spsessions[0].execute('wr m', timeout=90)
            time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(0)

            if self.reboot_required == 1:
                self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)