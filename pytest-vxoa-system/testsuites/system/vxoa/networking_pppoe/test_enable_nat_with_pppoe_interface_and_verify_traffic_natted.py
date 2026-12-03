import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re
import random
import lab_credentials


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestEnableNATWithPPPoEAndVerifyTrafficNatted
]
class TestEnableNATWithPPPoEAndVerifyTrafficNatted(FlowsHelpers, TestCase):
    """
    VXOA-27735: Enable NAT with pppoe interface and check if the traffic is getting natted
        -Enable inbound NAT and outbound NAT and select the pppoe interface IP as NAT IP
        -Initiate first inbound traffic and see if it is getting natted
        -Initiate outbound traffic and check if it is getting natted.
        -Add a custom rule with protocol IP and NAT IP as pppoe interface IP and check if tragic is getting natted.
        -Use source NAT option as NAT type and NAT IP as pppoe interface IP and check if the traffic is getting natted        
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxa', 'autop-vxb']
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
        self.tgs_name = ['autop-tga', 'autop-tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxa_wan0 = self.tb_params['vxa-wan0-ip']
        self.vxa_lan0 = self.tb_params['vxa-lan0-ip']
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        self.vxb_lan0 = self.tb_params['vxb-lan0-ip']
        self.wanem_eth1 = self.tb_params['wanem1-eth1']
        self.tga_eth1 = self.tb_params['tga-eth1']
        self.tgb_eth1 = self.tb_params['tgb1-eth1']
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
        self.pppoe_ip = ''
        self.pppoe_state = ''
        # Use different built-in application to test different flow types
        self.binApp = ['icmp', 'ecorg_tcpperf', 'yahoo_im']
        self.ports = [['0'], ['2153'], ['5001']]

    def test_EnableNATWithPPPoEAndVerifyTrafficNatted(self):
        self.step.genStep("Config PPPoE on %s" % self.vrs_name[0])
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Config PPPoE on %s" % self.sp_name[0])
        self.__addRemovePPPoE('add')
        self.__configPPPoE()
        self.__verifyPPPoEStateAndIP()

        self.step.genStep("Enable Subnet Sharing")
        self.__configSubnetSharing()

        # Config ip route for autop-tga on autop-rtrA to go through ppp0:
        # ip route <redacted-ip> 255.255.255.0 10.12.120.*(ppp0 ip address)
        self.step.genStep("Config ip route for %s on %s" % (self.tgs_name[0], self.vrs_name[0]))
        vxa_tga_subnet = re.findall(r'.*\.', self.tga_eth1)[0] + '0'
        self.vrs[0]['vr_sess'].execute("", timeout=60)
        self.vrs[0]['vr_sess'].execute('conf t')
        self.vrs[0]['vr_sess'].execute(('no ip route %s 255.255.255.0') % vxa_tga_subnet)
        self.vrs[0]['vr_sess'].execute(('ip route %s 255.255.255.0 %s') % (vxa_tga_subnet, self.pppoe_ip))
        self.vrs[0]['vr_sess'].execute('end')
        self.vrs[0]['vr_sess'].execute('write mem')
        time.sleep(15)
        ret = self.vrs[0]['vr_sess'].execute('sh run | s ip route')
        self.step.genInfo(ret)

        self.step.genStep('Disable NAT policies')
        disableNATPolicy(self.spsessions[0], 10)

        self.step.genStep("Disable 'IP Id auto optimization' and 'TCP auto optimization'")
        self.spsessions[0].execute('system auto-ipid disable')
        self.spsessions[0].execute('system auto-syn disable')

        self.step.genStep("Enable NAT All inbound/outbound and select the pppoe interface IP as NAT IP")
        self.spsessions[0].execute("system nat-all-inbound nat-ip %s fallback disable" % self.pppoe_ip)
        self.spsessions[0].execute("system nat-all-outbound nat-ip %s fallback disable" % self.pppoe_ip)

        self.step.genStep("Initiate first inbound traffic and check if it is getting natted")
        self.__sendAndVerifyFlowNatted('inbound', 1)

        self.step.genStep("Initiate outbound traffic and check if it is getting natted")
        self.__sendAndVerifyFlowNatted('outbound', 1)

        self.step.genStep("Disable NAT All inbound/outbound")
        self.spsessions[0].execute("system nat-all-inbound disable")
        self.spsessions[0].execute("system nat-all-outbound disable")

        self.step.genStep("Add a custom rule with protocol IP and NAT IP as pppoe interface IP")
        self.spsessions[0].execute("nat-map map1 10 comment ''")
        self.spsessions[0].execute("nat-map map1 10 match matchstr protocol:ip")
        nat_policy = "nat-type no-nat direction none nat-ip %s" % self.pppoe_ip
        self.step.genInfo("nat_policy: %s" % nat_policy)
        self.spsessions[0].execute("nat-map map1 10 set %s fallback disable" % nat_policy)

        self.step.genStep("Initiate inbound/outbound traffic and check if traffic is getting natted")
        self.__sendAndVerifyFlowNatted('inbound', 0)
        self.__sendAndVerifyFlowNatted('outbound', 0)

        self.step.genStep("Use source NAT option as NAT type and NAT IP as pppoe interface IP")
        self.spsessions[0].execute("nat-map map1 10 comment ''")
        self.spsessions[0].execute("nat-map map1 10 match matchstr protocol:ip")
        nat_dir = 'inbound' if random.randint(0, 1) ==1 else 'outbound'
        nat_policy = "nat-type source-nat direction %s nat-ip %s" % (nat_dir, self.pppoe_ip)
        self.step.genInfo("nat_policy: %s" % nat_policy)
        self.spsessions[0].execute("nat-map map1 10 set %s fallback disable" % nat_policy)

        self.step.genStep("Initiate inbound/outbound traffic and check if traffic is getting natted")
        self.__sendAndVerifyFlowNatted('inbound', 1 if nat_dir=='inbound' else 0)
        self.__sendAndVerifyFlowNatted('outbound', 1 if nat_dir=='outbound' else 0)

    def __addRemovePPPoE(self, opt='add'):
        self.step.genStep("Config PPPoE on %s on %s" % (self.pppoe_if, self.sp_name[0]))
        cmd_x = 'interface %s virtual pppoe' % self.pppoe_name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd)
        cmd_z = 'etherdev %s' % self.pppoe_if
        if opt == 'remove':
            self.spsessions[0].execute('no %s' % cmd_x, timeout=90)
        if opt == 'add':
            self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
        self.step.genStep("Sleep 90 seconds")
        time.sleep(90)

    def __configPPPoE(self):
        self.step.genStep("Remove wan0 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr2')

        self.step.genStep("Add a pppoe interface to the deployment page on %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
        self.spsessions[0].execute('system router %s create interface %s wan' % (self.pppoe_rtr, self.pppoe_name))
        self.spsessions[0].execute('system router %s pppoe %s inbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s outbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (self.pppoe_rtr, self.pppoe_id))

    def __verifyPPPoEStateAndIP(self, exp_state='UP', exp_cnt=1):
        self.step.genStep("Sleep 60 seconds for getting pppoe ip address")
        time.sleep(60)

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
        assert_equal(len(ips), exp_cnt)

        ret2 = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_name)
        self.pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret2, re.M)[0]
        self.step.genStep("Verify PPPoE %s ip address: %s" % (self.pppoe_name, self.pppoe_ip))
        assert_true(self.pppoe_ip != '')

        if self.pppoe_ip != '' and self.pppoe_ip != ('0.0.0.0'):
            self.reboot_required = 0

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def __abortFlow(self, is_wait=1):
        self.step.genStep("Stop exist traffic.")
        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

        if is_wait==1:
            self.step.genStep("Sleep 20 seconds")
            time.sleep(20)

    def __sendAndVerifyFlowNatted(self, flow_direction='outbound', natted=1):
        for num in range(0, 3):
            ftype = self.binApp[num]
            self.step.genStep("Test %s traffic(%s) with NAT(%s)" % (flow_direction, ftype, natted))
            self.__abortFlow()

            nat_1 = self.__getNATStatistics(num, 0)

            if flow_direction == 'inbound':
                self.step.genStep('Send traffic(%s) from %s to %s' % (ftype, self.tgs_name[1], self.tgs_name[0]))
                if num == 0:
                    pinging(self.tgs[1], self.tgs[0])
                elif num == 1:
                    sendTrafficsOnPortsByTcpPerf(self.tgs[0], self.tgs[1], ports=self.ports[1])
                elif num == 2:
                    sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ports=self.ports[2], protocol='udp')
            elif flow_direction == 'outbound':
                self.step.genStep('Send traffic(%s) from %s to %s' % (ftype, self.tgs_name[0], self.tgs_name[1]))
                if num == 0:
                    pinging(self.tgs[0], self.tgs[1])
                elif num == 1:
                    sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[num])
                elif num == 2:
                    sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ports=self.ports[num], protocol='udp')

            self.step.genStep("Sleep 15 seconds")
            time.sleep(15)
            # NO NEED to verify flow count to speed up the test
            #self.__verifyFlowCount(port_index=num, expected=1, flow_direction=flow_direction)

            nat_2 = self.__getNATStatistics(num, 1)
            if natted==1:
                self.step.genStep("Verify traffic(%s) is getting Natted(%s): %s > %s" % (ftype, natted, nat_2, nat_1))
                assert_true(nat_2 > nat_1)
            else:
                self.step.genStep("Verify traffic(%s) is getting Natted(%s): %s == %s" % (ftype, natted, nat_2, nat_1))
                assert_equal(nat_2, nat_1)

    def __verifyFlowCount(self, port_index=0, expected=0, flow_direction='outbound'):
        self.step.genStep("Expected %s flows: %s" % (self.binApp[port_index], expected))
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)
        self.flow_cnt = 0
        for i in range(10):
            self.flows = self.getFlows([3, 9, 16, 27], other_app='no', ports=self.ports[port_index])
            self.step.genInfo("---------Loop %s: %s." % (i+1,self.flows))
            self.flow_cnt = 0
            for num, flow in enumerate(self.flows):
                if flow[0] == self.binApp[port_index]:
                    if flow_direction == 'outbound' and flow[1] == self.tga_eth1 and flow[2] == self.tgb_eth1:
                        self.step.genStep("Matched %s flow: %s" % (flow_direction, flow))
                        self.flow_cnt += 1
                    elif flow_direction == 'inbound' and flow[1] == self.tgb_eth1 and flow[2] == self.tga_eth1:
                        self.flow_cnt += 1
                        self.step.genStep("Matched %s flow: %s" % (flow_direction, flow))
            if self.flow_cnt == expected:
                break
            self.step.genStep("Sleep 10 seconds")
            time.sleep(10)

        self.step.genStep("Get Flows: %s" % self.flows)
        assert_equal(self.flow_cnt, expected)

    def __getNATStatistics(self, port_index=0, cnt=0):
        ab = 'after' if cnt == 1 else 'before'
        self.step.genStep("Get NAT Statistics with 'show nat statistics' %s %s flow" % (ab, self.binApp[port_index]))
        result = self.spsessions[0].execute('show nat statistics')
        nat_cnt = 0
        if port_index == 1:
            nat_cnt = int(re.findall(r'Total NAT Tcp flow\s{4}:.*?(\d+)', result, re.M)[0])
        elif port_index == 2:
            nat_cnt = int(re.findall(r'Total NAT Udp flow\s{4}:.*?(\d+)', result, re.M)[0])
        elif port_index == 0:
            nat_cnt = int(re.findall(r'Total NAT Icmp flow\s{3}:.*?(\d+)', result, re.M)[0])
        return nat_cnt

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
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 3))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.__abortFlow(0)

            # Config ip route for autop-tga on autop-rtrA to go through wan0:
            # ip route <redacted-ip> 255.255.255.0 <redacted-ip>
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
            self.step.genStep("Regain VRs session")
            self.vrs = createSpecificVRInfo(self.vrs_name)
            self.step.genStep("Config ip route for %s on %s" % (self.tgs_name[0], self.vrs_name[0]))
            vxa_tga_subnet = re.findall(r'.*\.', self.tga_eth1)[0] + '0'
            self.vrs[0]['vr_sess'].execute("", timeout=60)
            self.vrs[0]['vr_sess'].execute('conf t')
            self.vrs[0]['vr_sess'].execute(('no ip route %s 255.255.255.0') % vxa_tga_subnet)
            self.vrs[0]['vr_sess'].execute(('ip route %s 255.255.255.0 %s') % (vxa_tga_subnet, self.vxa_wan0))
            self.vrs[0]['vr_sess'].execute('end')
            self.vrs[0]['vr_sess'].execute('write mem')
            time.sleep(15)
            ret = self.vrs[0]['vr_sess'].execute('sh run | s ip route')
            self.step.genInfo(ret)

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Disable NAT policies')
            disableNATPolicy(self.spsessions[0], 10)

            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)

            self.step.genStep("Remove PPPoE interfaces")
            self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
            self.spsessions[0].execute('no interface %s virtual pppoe' % self.pppoe_name, timeout=90)
            self.spsessions[0].execute('wr m', timeout=90)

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