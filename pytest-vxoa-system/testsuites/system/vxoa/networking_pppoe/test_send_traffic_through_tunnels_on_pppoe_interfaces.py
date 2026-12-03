import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.TestSendTrafficThroughTunnelsOnPPPoEInterfaces
]
class TestSendTrafficThroughTunnelsOnPPPoEInterfaces(FlowsHelpers, TestCase):
    """
    vxoa-4582:Test the traffic flowing through all the above created tunnels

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
        self.vrs_name = ['autop-rtrB1','autop-rtrB2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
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
        self.vxb_wan1 = self.tb_params['vxb-wan1-ip']
        self.vxb_lan1 = self.tb_params['vxb-lan1-ip']
        self.tga_eth1 = self.tb_params['tga-eth1']
        self.tgb_eth1 = self.tb_params['tgb1-eth1']
        # PPPoE settings
        self.pppoe_usr = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_usr, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan0],
            [self.pppoe_usr, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan1]
        ]
        self.pppoe_init = [
            # ['appliance', 'id', 'name', 'interface', 'rtr', 'user', 'pwd']
            [1, 0, 'ppp0', 'wan0', 'rtr5', self.pppoe_usr, self.pppoe_pwd],
            [1, 1, 'ppp1', 'wan1', 'rtr6', self.pppoe_usr, self.pppoe_pwd]
        ]
        # pppoe ips
        self.pppoe_ips = []
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        # ports
        self.binApp = ['icmp', 'ecorg_tcpperf', 'iperf']
        self.ports = [['0'], ['2153'], ['5001']]
        # flows
        self.flowscli = FlowsCli()
        # expected flow go through tunnel
        self.flows_expected = [1, 1, 1]
        # tunnel types
        self.tunnel_types = {
            'IPSec': ['gre_sp'],
            'UDP': ['udp'],
            'GRE': ['gre'],
            'Passthrough': ['no_encap', 'gre_ip']
        }

    def test_SendTrafficThroughTunnelsOnPPPoEInterfaces(self):
        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Config PPPoE on %s" % name)
            configVRPPPoE(self.vrs[num]['vr_sess'], self.pppoe_config[num])

        self.step.genStep("Remove wan0 wan1/lan1 from %s" % self.sp_name[1])
        list(map(lambda x: self.spsessions[1].execute('no system router rtr%s' % x), list(range(2, 5))))

        for pppoe in self.pppoe_init:
            sp = pppoe[0]
            self.step.genStep("Config PPPoE %s on %s on %s" % (pppoe[2], pppoe[3], self.sp_name[sp]))
            cmd_x = 'interface %s virtual pppoe' % pppoe[2]
            cmd_y = '%s username %s password %s etherdev %s' % (cmd_x, pppoe[5], pppoe[6], pppoe[3])
            self.spsessions[sp].execute(cmd_y, timeout=90)
            self.spsessions[sp].execute('wr m', timeout=90)
            self.step.genStep("Sleep 30 seconds")
            time.sleep(30)
            self.step.genStep("Add a pppoe interface %s to the deployment page on %s" % (pppoe[2],self.sp_name[sp]))
            self.spsessions[sp].execute('no system router %s' % pppoe[4])
            self.spsessions[sp].execute('system router %s create interface %s wan' % (pppoe[4], pppoe[2]))
            self.spsessions[sp].execute('system router %s pppoe %s inbound-max-bw 2000' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('system router %s pppoe %s outbound-max-bw 2000' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('system router %s pppoe %s security-mode 0' % (pppoe[4], pppoe[1]))
            self.step.genStep("Sleep 15 seconds")
            time.sleep(15)

        self.step.genStep("Sleep 60 seconds for getting pppoe ip address")
        time.sleep(60)

        self.pppoe_ips = self.__verifyPPPoE()

        # modify autop-rtrb1/autop-rtrb2 ip route for tgb to go through the pppoe interface ppp0/ppp1
        tgb_subnet = re.findall(r'.*\.', self.tgb_eth1)[0] + '0'
        for num, name in enumerate(self.vrs_name):
            vxb_ppp = self.pppoe_ips[num]
            self.step.genStep("Config ip route on %s to go through ppp%s: %s" % (name, num, vxb_ppp))
            self.vrs[num]['vr_sess'].execute('')
            self.vrs[num]['vr_sess'].execute('conf t')
            self.vrs[num]['vr_sess'].execute('no ip route %s 255.255.255.0' % tgb_subnet)
            self.vrs[num]['vr_sess'].execute('ip route %s 255.255.255.0 %s' % (tgb_subnet, vxb_ppp))
            self.vrs[num]['vr_sess'].execute('end')
            self.vrs[num]['vr_sess'].execute('write mem')

        for tnt in sorted(self.tunnel_types, reverse=True):
            self.step.genStep("Test %s tunnels" % tnt)
            tunnel_mode = self.tunnel_types[tnt][0]
            if tnt == 'Passthrough':
                r_idx = random.randint(0, 1)
                tunnel_mode = self.tunnel_types[tnt][r_idx]
            tunnel_1 = 'vxa_wan0_vxb_ppp0_%s' % tnt
            tunnel_2 = 'vxa_wan0_vxb_ppp1_%s' % tnt
            tunnel_3 = 'vxb_ppp0_vxa_wan0_%s' % tnt
            tunnel_4 = 'vxb_ppp1_vxa_wan0_%s' % tnt
            self.tunnels = [
                # [Tunnel Alias, Local IP, Remote IP, Passthrough Tunnel Mode, Appliance]
                [tunnel_1, self.vxa_wan0, self.pppoe_ips[0], tunnel_mode, 0],
                [tunnel_2, self.vxa_wan0, self.pppoe_ips[1], tunnel_mode, 0],
                [tunnel_3, self.pppoe_ips[0], self.vxa_wan0, tunnel_mode, 1],
                [tunnel_4, self.pppoe_ips[1], self.vxa_wan0, tunnel_mode, 1]
            ]
            self.exp_tn = [2, 2]
            self.step.genStep("Enable Subnet Sharing")
            self.__configSubnetSharing()
            self.step.genStep("Config %s tunnels" % tnt)
            self.__configTunnels(tnt)
            random_int = random.randint(1, 2)
            self.step.genStep("Random to test flow in tunnel: %s" % random_int)
            tn_a = tunnel_2 if random_int==2 else tunnel_1
            tn_b = tunnel_4 if random_int==2 else tunnel_3
            # Route Policies
            self.routeMaps = [
                # [Priority, Match Cirteria IP Source, Match Cirteria IP Dest, Destination, Fallback, Appliance]
                [10, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], tn_a, 'pass-through', 0],
                [10, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip'], tn_b, 'pass-through', 1]
            ]
            self.step.genStep("Config Route Policies")
            self.__configRoutePolicies()
            self.step.genStep("Test the traffic flowing through %s tunnels: %s" % (tnt, tn_a))
            self.__sendAndVerifyFlow(1, tn_a)

    def __verifyPPPoE(self, exp_state='UP', exp_cnt=2):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 10):
            output = self.spsessions[1].execute('show interfaces virtual', timeout=60)
            state_cnt = output.count(exp_state)
            self.step.genInfo("Loop: %d, State: %s, Count/Expected: %d/%d" % (num + 1, exp_state, state_cnt, exp_cnt))
            if state_cnt == exp_cnt:
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            else:
                self.step.genInfo("Sleep 30 seconds and try again")
                time.sleep(30)
        self.step.genStep("Verify PPPoE interface IPs: %s" % ips)
        assert_equal(len(ips), exp_cnt)
        return ips

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def __configTunnels(self, tunnel_type='UDP'):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=20)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto %s" % (tn[0], tn[1], tn[2], tn[3]))
                    if tunnel_type == 'IPSec':
                        sess.execute("interface tunnel %s ipsec preshared-key %s" % (tn[0], lab_credentials.get('ipsec_psk')))
                        sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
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

    def __configRoutePolicies(self):
        for num,sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies on %s.' % self.sp_name[num])
            deleteRoutePolicies(sess)
            self.step.genStep('Add new Route Policies on %s.' % self.sp_name[num])
            for rp in self.routeMaps:
                if rp[-1] == num:
                    scr_ip = re.findall(r'.*\.', rp[1])[0] + '0/24'
                    dst_ip = re.findall(r'.*\.', rp[2])[0] + '0/24'
                    sess.execute('route-map map1 %s comment ""' % rp[0])
                    sess.execute('route-map map1 %s match matchstr src_ip:%s,dst_ip:%s' % (rp[0], scr_ip, dst_ip))
                    sess.execute('route-map map1 %s set tunnel %s if-down %s' % (rp[0], rp[3], rp[4]))
                    sess.execute('write memory')
                    sess.execute('show route-map map1')

    def __abortFlow(self):
        self.step.genStep("Stop exist traffic.")
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def __sendAndVerifyFlow(self, flow_expected=1, tunnel_expected=''):
        self.__abortFlow()

        self.step.genStep("Verify 0 ping flow")
        self.__verifyFlowCount(0, 0, '')

        # test icmp
        self.step.genStep('Send traffic from %s to %s with ping' % (self.tgs_name[0],self.tgs_name[1]))
        pinging(self.tgs[0], self.tgs[1])
        self.step.genStep('Sleep 20 seconds')
        time.sleep(20)
        self.step.genStep('Verify 1 ping flows on %s' % self.sp_name[0])
        self.__verifyFlowCount(0, 1, tunnel_expected)

        self.__abortFlow()

        self.step.genStep("Verify 0 tcpperf flow")
        self.__verifyFlowCount(1, 0, '')

        # test tcpperf
        self.step.genStep('Send traffic from %s to %s with tcpperf' % (self.tgs_name[0],self.tgs_name[1]))
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1], bw=500000)
        self.step.genStep('Sleep 20 seconds')
        time.sleep(20)
        self.step.genStep('Verify 1 tcpperf flows on %s' % self.sp_name[0])
        self.__verifyFlowCount(1, 1, tunnel_expected)

        self.__abortFlow()

        self.step.genStep("Verify 0 iperf flow")
        self.__verifyFlowCount(2, 0, '')

        # test iperf
        self.step.genStep('Send traffic from %s to %s with iperf' % (self.tgs_name[0],self.tgs_name[1]))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2], protocol='udp', bw='50K')
        self.step.genStep('Sleep 20 seconds')
        time.sleep(20)
        self.step.genStep('Verify 1 iperf flows on %s' % self.sp_name[0])
        self.__verifyFlowCount(2, 1, tunnel_expected)

        self.__abortFlow()

    def __verifyFlowCount(self, port_index=0, expected=0, tunnel='a2b'):
        flows = self.getFlows([3, 9, 16, 27], other_app='no', ports=self.ports[port_index])
        self.step.genStep("Get Flows: %s" % flows)
        flow_cnt = 0
        flow_tun = ''
        for flow in flows:
            if self.binApp[port_index] in flow[0] and flow[1] == self.tga_eth1 and flow[2] == self.tgb_eth1:
                self.step.genStep("Matched Flow: %s" % flow)
                flow_cnt += 1
                flow_tun = flow[3]
        assert_equal(flow_cnt, expected)
        if tunnel != '':
            assert_equal(flow_tun, tunnel)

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
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.spsessions[0].execute('active-flows reset-all')

            # restore autop-rtrb1/autop-rtrb2 ip route for tgb to go through wan0/wan1
            tgb_subnet = re.findall(r'.*\.', self.tgb_eth1)[0] + '0'
            for num, name in enumerate(self.vrs_name):
                vxb_wan = self.vxb_wan1 if num == 1 else self.vxb_wan0
                self.step.genStep("Config ip route on %s to go through wan%s: %s" % (name, num, vxb_wan))
                self.vrs[num]['vr_sess'].execute('')
                self.vrs[num]['vr_sess'].execute('conf t')
                self.vrs[num]['vr_sess'].execute('no ip route %s 255.255.255.0' % tgb_subnet)
                self.vrs[num]['vr_sess'].execute('ip route %s 255.255.255.0 %s' % (tgb_subnet, vxb_wan))
                self.vrs[num]['vr_sess'].execute('end')
                self.vrs[num]['vr_sess'].execute('write mem')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            for sess in self.spsessions:
                deleteRoutePolicies(sess)

            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)

            self.step.genStep("Remove PPPoE interfaces")
            for pppoe in self.pppoe_init:
                sp = pppoe[0]
                self.spsessions[sp].execute('no system router %s' % pppoe[4])
                self.spsessions[sp].execute('no interface %s virtual pppoe' % pppoe[2], timeout=90)
                self.spsessions[sp].execute('wr m', timeout=90)
                time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(1)

            if self.reboot_required == 1:
                self.__rebootAppliance(1)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
