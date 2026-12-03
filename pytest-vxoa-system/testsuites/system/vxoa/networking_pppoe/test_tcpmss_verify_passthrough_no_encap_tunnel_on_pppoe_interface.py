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
    pytest.mark.networking_pppoe_common,
    pytest.mark.test_tcpmss_verify_passthrough_no_encap_tunnel_on_pppoe_interface
]
class TestTcpVerifyPassthroughNoencapTunnelOnPPPoEInterface(FlowsHelpers, TestCase):
    """
    vxoa-4582:Test the traffic flowing through all the above created tunnels,8.1.7+

    author: lyang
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
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond830 = compareApplianceVersion(self.spsessions[0], "8.3.0")
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        # TGs
        self.tgs_name = ['autop-tga', 'autop-tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B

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
        self.binApp = ['icmp', 'ecorg_tcpperf', 'yahoo_im']
        self.ports = [['0'], ['2153'], ['5001']]
        # flows
        self.flowscli = FlowsCli()
        # expected flow go through tunnel
        self.flows_expected = [1, 1, 1]
        # tunnel types
        self.tunnel_types = {
            'Passthrough': ['no_encap']
        }
        self.sp1_default_max_tcp_mss = '9000'
        self.sp2_default_max_tcp_mss = '9000'
        self.interface = "lan0"
        self.reboot_required = False
        self.skip_errors = False
        self.sp1_max_tcp_mss = None
        self.sp2_max_tcp_mss = None
        self.traffic_port = None
        self.tcp_mss_should_match = None
        self.reboot_required = False
        self.skip_errors = True
        self.isBoost = False
        self.bidirectional_traffic = False
        self.pt_name = ""
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.init()

    def init(self):
        self.tnt = "passthrough"
        self.tunnel_mode = "no_encap"
        self.default_max_tcp_mss = "9000"
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [2015]
        self.tcp_mss_should_match = True

    def test_tcpmss_verify_passthrough_no_encap_tunnel_on_pppoe_interface(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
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
            # DO NOT RUN below line or it will cause the pre virtual pppoe FAIL to get ip addresss.
            #self.spsessions[sp].execute('no %s' % cmd_x)
            self.spsessions[sp].execute(cmd_y, timeout=90)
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

        for num, pppoe_ip in enumerate(self.pppoe_ips):
            self.__updateVRRoute(num, 'ppp%s' % num, pppoe_ip)

        tn_a = 'vxa_wan0_vxb_tgb1_%s_%s' % (self.tnt, self.tunnel_mode)
        tn_b = 'vxb_tgb1_vxa_wan0_%s_%s' % (self.tnt, self.tunnel_mode)
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Passthrough Tunnel Mode, Appliance]
            [tn_a, self.vxa_wan0, self.pppoe_ips[0], self.tunnel_mode, 0],
            [tn_b, self.pppoe_ips[0], self.vxa_wan0, self.tunnel_mode, 1]
        ]
        self.step.genStep("Enable Subnet Sharing")
        self.__configSubnetSharing()
        self.step.genStep("Config Tunnels")
        self.__configTunnels()
        self.step.genStep('On appliance A, config max tcp mss')
        self.configMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss)

        self.verifyMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss, self.tcp_mss_should_match)

        self.step.genStep('On appliance B, config max tcp mss')
        self.configMaxTcpMss(self.spsessions[1], self.sp2_max_tcp_mss)

        self.verifyMaxTcpMss(self.spsessions[1], self.sp2_max_tcp_mss, self.tcp_mss_should_match)

        self.step.genStep("Test the traffic flowing through %s tunnels: %s" % (self.tnt, tn_a))

        self.check_tcp_dump(self.spsessions[0], self.sp1_max_tcp_mss, self.sp2_max_tcp_mss, self.tgb, self.tga)

    def configMTU(self):
        self.step.genStep('Configure Applicances MTU for wan0 and lan0')
        for sess in self.spsessions:
            sess.execute("interface wan0 mtu 9000")
            sess.execute("interface lan0 mtu 9000")

    def restoreMTU(self):
        self.step.genStep('Configure Applicances MTU for wan0 and lan0')
        for sess in self.spsessions:
            sess.execute("interface wan0 mtu 1500")
            sess.execute("interface lan0 mtu 1500")

    def configMaxTcpMss(self, sps, max_tcp_mss):
        self.step.genStep('Config max-tcp-mss on appliance: %s.' % max_tcp_mss)
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        sps.execute("system max-tcp-mss %s" % max_tcp_mss)

    def verifyMaxTcpMss(self, sps, max_tcp_mss, tcp_mss_should_match=True):
        self.step.genStep('Verify max-tcp-mss on appliance.')
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        max_tcp_mss_value = getSystemInfo(sps)['Maximum TCP MSS option value']
        self.step.genInfo('max_tcp_mss_value: %s, max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
        if len(max_tcp_mss_value)>0:
            if tcp_mss_should_match:
                self.step.genInfo('max_tcp_mss_value: %s should match to max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
                assert_true(max_tcp_mss_value == max_tcp_mss)
            else:
                self.step.genInfo(
                    'max_tcp_mss_value: %s should not match to max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
                assert_false(max_tcp_mss_value == max_tcp_mss)
        else:
            assert_false(len(max_tcp_mss_value) == 0)

    def check_tcp_dump(self, sps, sp1_max_tcp_mss, sp2_max_tcp_mss, server, client):
        if sp1_max_tcp_mss is None:
            sp1_max_tcp_mss = "9000"
        if sp2_max_tcp_mss is None:
            sp2_max_tcp_mss = "9000"
        applianceCliToShell(sps)
        sps.execute("tcpdump -nn -i %s > /tmp/p1.pcap &" % self.interface)

        self.step.genStep('Use tcpperf to send trafficthrough from %s to %s ports %s.' % (self.traffic_port, client['datapath_ip'], server['datapath_ip']))
        sendTrafficsOnPortsByTcpPerf(server, client, duration=60, ports=self.traffic_port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 60s.')
        time.sleep(60)
        abortSendTrafficsByTcpPerf(server, client)
        time.sleep(5)
        sps.execute("killall tcpdump")
        if self.beyond830:
            output = sps.execute("cat /tmp/p1.pcap | grep 'mss' | grep 'ack '")
        else:
            output = sps.execute("cat /tmp/p1.pcap | grep ') ack' | grep -v 'sackOK'")
        applianceShellToCli(sps)

        if self.beyond830:
            act_mss_values = re.findall(r'mss (\d+)', output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, len(act_mss_values))
        else:
            act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (self.tga['datapath_ip'], self.tgb['datapath_ip']), output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, 3)

        max_tcp_mss = min(int(sp1_max_tcp_mss), int(sp2_max_tcp_mss))
        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, max_tcp_mss))
        max_act_tcp_mss = max(list(map(int, act_mss)))
        assert_true(int(max_act_tcp_mss) <= int(max_tcp_mss))

    def restoreMaxTcpMss(self):
        self.step.genStep('On appliance A, config max tcp mss to default')
        self.configMaxTcpMss(self.spsessions[0], self.sp1_default_max_tcp_mss)
        self.verifyMaxTcpMss(self.spsessions[0], self.sp1_default_max_tcp_mss)
        self.configMaxTcpMss(self.spsessions[1], self.sp2_default_max_tcp_mss)
        self.verifyMaxTcpMss(self.spsessions[1], self.sp2_default_max_tcp_mss)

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
        deleteTunnel(self.spsessions)
        createPtTunnels(self.spsessions, mode='no_encap')
        self.configPassthroughRoutePolicy()
        self.verifyTunnelStatus()

    def configPassthroughRoutePolicy(self, type="unshaped"):
        """
        :param type: shaped/unshaped type
        :return: nothing
        """
        self.step.genStep("Delete existing route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genStep("Add a new higher priority route policy, Set Action to Pass-through-Unshaped or pass-through shaped")

        for i, sess in enumerate(self.spsessions):
            sess.execute("route-map map1 10 match matchstr any")
            sess.execute("route-map map1 10 set pass-through %s" % type)

    def verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(30):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def __updateVRRoute(self, vr_id, nx_hp_if, nx_hp_ip):
        tg_route = re.findall(r'.*\.', self.tgb_eth1)[0] + '0'
        ret1 = self.vrs[vr_id]['vr_sess'].execute("sh run | in ip route %s" % tg_route)
        self.step.genStep("Get ip route for autop-tgb: %s" % ret1)

        self.step.genStep('Update ip route for autop-tgb to point to %s and nexthop is %s' % (nx_hp_if, nx_hp_ip))
        self.vrs[vr_id]['vr_sess'].execute(" ")
        self.vrs[vr_id]['vr_sess'].execute("conf t")
        cmds = ret1.split('\r\n')
        for i, row in enumerate(cmds):
            self.vrs[vr_id]['vr_sess'].execute("no %s" % row)
        self.vrs[vr_id]['vr_sess'].execute("ip route %s 255.255.255.0 %s" % (tg_route, nx_hp_ip))
        self.vrs[vr_id]['vr_sess'].execute("end")
        self.vrs[vr_id]['vr_sess'].execute("write mem")

        self.step.genStep("Sleep 10 seconds")
        time.sleep(10)

        ret2 = self.vrs[vr_id]['vr_sess'].execute("sh run | in ip route %s" % tg_route)
        self.step.genStep("Get ip route for autop-tgb: %s" % ret2)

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

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def __sendAndVerifyFlow(self, flow_expected=1, tunnel_expected=''):
        abortSendTrafficsByTcpPerf(self.tgb, self.tga)
        time.sleep(15)
        self.step.genStep("Verify 0 ping flow")
        self.__verifyFlowCount(0, 0, '')

        # test icmp
        self.step.genStep('Send traffic from %s to %s with ping' % (self.tgs_name[0],self.tgs_name[1]))
        pinging(self.tgs[0], self.tgs[1])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)
        self.step.genStep('Verify 1 ping flows on %s' % self.sp_name[0])
        self.__verifyFlowCount(0, 1, tunnel_expected)

        self.__abortFlow()

        self.step.genStep("Verify 0 tcpperf flow")
        self.__verifyFlowCount(1, 0, '')

        # test tcpperf
        self.step.genStep('Send traffic from %s to %s with tcpperf' % (self.tgs_name[0],self.tgs_name[1]))
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)
        self.step.genStep('Verify 1 tcpperf flows on %s' % self.sp_name[0])
        self.__verifyFlowCount(1, 1, tunnel_expected)

        self.__abortFlow()

        self.step.genStep("Verify 0 iperf flow")
        self.__verifyFlowCount(2, 0, '')

        # test iperf
        self.step.genStep('Send traffic from %s to %s with iperf' % (self.tgs_name[0],self.tgs_name[1]))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2], protocol='udp')
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)
        self.step.genStep('Verify 1 iperf flows on %s' % self.sp_name[0])
        self.__verifyFlowCount(2, 1, tunnel_expected)

        self.__abortFlow()

    def __verifyFlowCount(self, port_index=0, expected=0, tunnel='a2b'):
        flows = self.getFlows([3, 9, 16, 27], other_app='no', ports=self.ports[port_index])
        self.step.genStep("Get Flows: %s" % flows)
        flow_cnt = 0
        flow_tun = ''
        for flow in flows:
            if flow[0] == self.binApp[port_index] and flow[1] == self.tga_eth1 and flow[2] == self.tgb_eth1:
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
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Stop flow')
            self.restoreMTU()
            abortSendTrafficsByTcpPerf(self.tgb, self.tga)
            self.restoreMaxTcpMss()
            self.spsessions[0].execute('active-flows reset-all')
            self.__updateVRRoute(0, 'wan0', self.vxb_wan0)
            self.__updateVRRoute(1, 'wan1', self.vxb_wan1)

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