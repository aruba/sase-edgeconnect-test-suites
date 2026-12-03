import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import lab_credentials
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestConfigStatefulOnPPPoEInterfaceAndCheckWanToLanTraffic
]
class TestConfigStatefulOnPPPoEInterfaceAndCheckWanToLanTraffic(FlowsHelpers, TestCase):
    """
    vxoa-4584:Configure SFW on PPPoE interface and check the wan to lan traffic

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxa']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['autop-rtrA']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Wanem
        self.wanemsession = createWanemCliSession(0)
        # TGs
        self.tgs_name = ['autop-tga']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxa_wan0 = self.tb_params['vxa-wan0-ip']
        self.tga_eth1 = self.tb_params['tga-eth1']
        self.wanem_eth1 = self.tb_params['wanem1-eth1']
        # PPPoE settings
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan0'
        self.pppoe_rtr = 'rtr3'
        self.pppoe_user = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'chap'
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxa_wan0]
        ]
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        # pppoe ip and state
        self.pppoe_ip = ''
        self.pppoe_state = ''
        # ports
        self.ports = ['0']

    def test_ConfigStatefulOnPPPoEInterfaceAndCheckWanToLanTraffic(self):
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

        self.step.genStep("Sleep 60 seconds for getting ip address for PPPoE %s" % self.pppoe_name)
        time.sleep(60)

        self.__verifyPPPoE()

        ret2 = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_name, timeout=60)
        self.pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret2, re.M)[0]
        self.step.genStep("Verify PPPoE %s ip address: %s" % (self.pppoe_name, self.pppoe_ip))
        assert_true(self.pppoe_ip != '')

        if self.pppoe_ip != '' and self.pppoe_ip != '0.0.0.0':
            self.reboot_required = 0

        self.step.genStep("Config ip route to go through ppp0 on %s" % self.vrs_name[0])
        self.vrs[0]['vr_sess'].execute('')
        self.vrs[0]['vr_sess'].execute('conf t')
        tga_subnet = re.findall(r'.*\.', self.tga_eth1)[0] + '0'
        self.vrs[0]['vr_sess'].execute('no ip route %s 255.255.255.0' % tga_subnet)
        self.vrs[0]['vr_sess'].execute('ip route %s 255.255.255.0 %s' % (tga_subnet, self.pppoe_ip))
        self.vrs[0]['vr_sess'].execute('end')
        self.vrs[0]['vr_sess'].execute('write mem')

        self.step.genStep("Enable Subnet Sharing")
        self.__configSubnetSharing()

        self.step.genStep("Send and verify before enable Stateful")
        self.__sendAndVerifyFlow(stateful=0)

        self.step.genStep("Enable Harden on PPPoE interface")
        self.spsessions[0].execute('system router %s pppoe %s security-mode 2' % (self.pppoe_rtr, self.pppoe_id))

        self.step.genStep("Send and verify after enable Stateful")
        self.__sendAndVerifyFlow(stateful=1)

        self.step.genStep("Disable Harden on PPPoE interface")
        self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (self.pppoe_rtr, self.pppoe_id))

        self.step.genStep("Send and verify after disable Stateful")
        self.__sendAndVerifyFlow(stateful=0)

    def __verifyPPPoE(self, exp_state='UP', exp_cnt=1):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 10):
            output = self.spsessions[0].execute('show interfaces virtual', timeout=60)
            state_cnt = output.count(exp_state)
            self.step.genInfo("Loop: %d, State: %s, Count/Expected: %d/%d" % (num + 1, exp_state, state_cnt, exp_cnt))
            if state_cnt == exp_cnt:
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            else:
                self.step.genInfo("Sleep 15 seconds and try again")
                time.sleep(15)
        self.step.genStep("Verify PPPoE interface IPs: %s" % ips)
        assert_equal(len(ips), 1)

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def __abortFlow(self):
        self.step.genStep("Abort flow")
        self.tgs[0]['tgsess'].execute('killall -9 ping')
        self.spsessions[0].execute('active-flows reset-all')
        self.wanemsession.execute('killall -9 ping')

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def __sendAndVerifyFlow(self, stateful=0):
        self.__abortFlow()

        self.step.genStep("Ping out from appliance, it should get response")
        self.step.genStep('Send traffic from %s to wanem eth1 with ping' % self.tgs_name[0])
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.wanem_eth1)
        self.__verifyFlowCount(1)

        self.__abortFlow()

        self.step.genStep("Reverse to test again")

        self.step.genStep('Send traffic from wanem to %s with ping' % self.tgs_name[0])
        self.wanemsession.execute("ping %s > /dev/null &" % self.tga_eth1)
        if stateful==1:
            self.step.genStep("Ping appliance wan interface from outside, it should be BLOCKED")
            self.__verifyFlowCount(0, reversed=1)
            self.__verifyDrop()
        else:
            self.step.genStep("Ping appliance wan interface from outside, it should work normally")
            self.__verifyFlowCount(1, reversed=1)

    def __verifyFlowCount(self, expected=0, reversed=0):
        self.step.genStep("Verify %s ping flow" % expected)
        self.flow_cnt = 0
        for i in range(10):
            self.flows = self.getFlows([3, 9, 16, 27], other_app='no', ports=self.ports)
            self.step.genInfo("---------Loop %s: %s." % (i+1,self.flows))
            self.flow_cnt = 0
            for num, flow in enumerate(self.flows):
                if flow[0] == 'icmp':
                    if reversed == 0 and flow[1] == self.tga_eth1 and flow[2] == self.wanem_eth1:
                        self.flow_cnt += 1
                    elif reversed == 1 and flow[1] == self.wanem_eth1 and flow[2] == self.tga_eth1:
                        self.flow_cnt += 1
            if self.flow_cnt == expected:
                break
            self.step.genStep("Sleep 10 seconds")
            time.sleep(10)

        self.step.genStep("Get Flows: %s" % self.flows)
        assert_equal(self.flow_cnt, expected)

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
        self.spsessions[sp].execute('reboot clean')
        self.step.genStep("Reboot appliance")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 30 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(30)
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
            self.__abortFlow()

            self.step.genStep("Config ip route to go through wan0 on %s" % self.vrs_name[0])
            self.vrs = createSpecificVRInfo(self.vrs_name)
            self.vrs[0]['vr_sess'].execute('')
            self.vrs[0]['vr_sess'].execute('conf t')
            tga_subnet = re.findall(r'.*\.', self.tga_eth1)[0] + '0'
            self.vrs[0]['vr_sess'].execute('no ip route %s 255.255.255.0' % tga_subnet)
            self.vrs[0]['vr_sess'].execute('ip route %s 255.255.255.0 %s' % (tga_subnet, self.vxa_wan0))
            self.vrs[0]['vr_sess'].execute('end')
            self.vrs[0]['vr_sess'].execute('write mem')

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