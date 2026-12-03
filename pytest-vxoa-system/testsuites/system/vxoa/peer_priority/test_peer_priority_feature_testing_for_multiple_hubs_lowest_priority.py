import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_peer_priority,
    pytest.mark.peer_priority,
    pytest.mark.TestPeerPriorityFeatureTestingForMultipleHubsLowestPriority
]
class TestPeerPriorityFeatureTestingForMultipleHubsLowestPriority(TestCase):
    """
    vxoa-3836:Peer Priority feature testing for multiple hubs - Lowest Priority
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # appliances vxc is hub, vxa,vxb are spokes.
        self.sp_name = ['vxc', 'vxa', 'vxb']
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('c'),
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b')
        ]
        for i, sp in enumerate(self.sps):
            self.step.genInfo('%s: %s' % (self.sp_name[i], sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # tgs
        self.tgs_name = ['tgc', 'tga']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # vxc wan0
        self.spc_wan0 = self.tb_para['SP3_APPIP']
        # vxa bvi0
        self.spa_bvi0 = self.tb_para['SP1_APPIP']
        # vxb wan0
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['c2a', self.spc_wan0, self.spa_bvi0, 0],
            ['c2b', self.spc_wan0, self.spb_wan0, 0],
            ['a2c', self.spa_bvi0, self.spc_wan0, 1],
            ['b2c', self.spb_wan0, self.spc_wan0, 2],
        ]
        # verify tunnels
        self.exp_tn = [2, 1, 1]
        # subnets added by user
        self.tgc_subnet = re.findall(r'.*\.', self.tgs[0]['datapath_ip'])[0] + '0/24'
        self.tga_subnet = re.findall(r'.*\.', self.tgs[1]['datapath_ip'])[0] + '0/24'
        self.user_subnets = [
            # [Subnet/Mask, Metric, Is Local, Advertise to Peers, Exclude, Comment, Appliance]
            # Local Preference subnet: <redacted-ip>/24
            # [self.tga_subnet, 50, 'disable', 'enable', 'disable', '', 0],
            [self.tga_subnet, 50, 'disable', 'enable', 'disable', '', 2]
        ]
        # peer priority list
        self.prioritys = [random.randint(1, 49), random.randint(51, 1023)]
        self.peer_list = [
            # [Peer Name, Weight, Test Loop]
            [self.sps[1]['name'], self.prioritys[0], 0],
            [self.sps[2]['name'], self.prioritys[1], 0],
            [self.sps[1]['name'], self.prioritys[1], 1],
            [self.sps[2]['name'], self.prioritys[0], 1]
        ]
        # default ports for testing
        self.ports = [['0'], ['5001'], ['2153']]
        # flows
        self.flowscli = FlowsCli()
        # tunnel down/up
        self.tn_down_up = ['c2a', 'c2b']
        # expected flow status
        self.exp_flow_status =['c2a', 'c2b', 'pass-through', 'None']
        # add lan side route for ppa-spc tgc
        self.tgc_datapath = re.findall(r'.*\.', self.tgs[0]['datapath_ip'])[0] + '0 /24'
        self.tgc_nexthop = self.tb_para['VR1_G1']
        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.beyond_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def __configSystemOptimization(self, status='disable'):
        for sp,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'IP Id auto optimization' and 'TCP auto optimization' on %s" % (status,self.sp_name[sp]))
            sess.execute('system auto-ipid %s' % status)
            sess.execute('system auto-syn  %s' % status)

    def __configLanSideRoute(self, sp=0):
        self.step.genStep("Config Lan Side Route for tgc on ppa-vxc")
        if 0 < self.vxoa_version <= 816:
            self.spsessions[sp].execute('ip datapath route %s %s metric 10' % (self.tgc_datapath, self.tgc_nexthop))
        else:
            self.spsessions[sp].execute('subnet %s nexthop %s' % (self.tgc_subnet, self.tgc_nexthop))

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
        # Verify tunnels are created and up/active
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sp_name[i]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def __adminUpDownTunnels(self, sp, tn, up_down):
        self.step.genStep("Admin %s tunnel %s on %s" % (up_down, tn, self.sp_name[sp]))
        self.spsessions[sp].execute("interface tunnel %s admin %s" % (tn, up_down))
        time.sleep(5)

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def __verifyPeerPriority(self, sp):
        self.step.genStep("View and verify Peer Priority List on %s" % self.sp_name[sp])
        response = self.spsessions[sp].execute("show system peer-list")
        peer_cnt = int(re.findall(r'Endpoints count:\s*(\d+)', response, re.M)[0])
        self.step.genInfo("Endpoints count: %s" % peer_cnt)
        if peer_cnt >=1:
            self.step.genInfo("Found %s of peers." % peer_cnt)
            rows = response.split('\r\n')
            for row in rows:
                if row.strip().startswith('idx'):
                    peer_row = row.split()
                    peer_name = peer_row[1]
                    peer_priority = int(re.findall(r'prio:\s*(\d+)', row, re.M)[0])
                    if peer_name == self.peer_list[sp][0]:
                        assert_equal(peer_priority, self.peer_list[sp][1])
        else:
            self.step.genInfo("No tunnel/peer or tunnel down.")

    def __deletePeerPriority(self, sp):
        self.step.genStep("Delete Peer Priority List on %s" % self.sp_name[sp])
        response = self.spsessions[sp].execute("show system peer-list")
        peer_cnt = int(re.findall(r'Endpoints count:\s*(\d+)', response, re.M)[0])
        self.step.genInfo("Endpoints count: %s" % peer_cnt)
        if peer_cnt >=1:
            self.step.genInfo("Found %s of peers." % peer_cnt)
            rows = response.split('\r\n')
            for row in rows:
                if row.strip().startswith('idx'):
                    peer_row = row.split()
                    peer_name = peer_row[1]
                    peer_priority = int(re.findall(r'prio:\s*(\d+)', row, re.M)[0])
                    if peer_priority != 1024:
                        self.step.genStep("Delete Peer Priority List %s from %s" % (peer_name, self.sp_name[sp]))
                        self.spsessions[sp].execute("no system peer-list %s" % peer_name)
        else:
            self.step.genInfo("No tunnel/peer or tunnel down.")

    def __configPeerPriority(self, sp, test_loop):
        self.step.genStep("Configure Peer Priority List on %s" % self.sp_name[sp])
        for pl in self.peer_list:
            if pl[-1] == test_loop:
                self.spsessions[sp].execute("system peer-list %s %s" % (pl[0], pl[1]))

    def __configUserSubnets(self):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Add user subnet on %s" % self.sp_name[sp])
            for subnet in self.user_subnets:
                if subnet[-1] == sp:
                    # remove
                    sess.execute("no subnet %s" % subnet[0])
                    if 0 < self.vxoa_version <= 816:
                        # add new one
                        sess.execute("subnet %s metric %s" % (subnet[0], subnet[1]))
                        sess.execute("subnet %s local %s" % (subnet[0], subnet[2]))
                        sess.execute("subnet %s advertize %s" % (subnet[0], subnet[3]))
                        sess.execute("subnet %s exclude %s" % (subnet[0], subnet[4]))
                        sess.execute("subnet %s comment '%s'" % (subnet[0], subnet[5]))
                    else:
                        # Manually added routes that not advertised to peer are considered as local on 8.1.7+.
                        sess.execute("subnet %s metric %s" % (subnet[0], subnet[1]))
                        if not self.beyond_821x:
                            sess.execute("subnet %s advertize %s" % (subnet[0], subnet[3]))
                        else:
                            sess.execute("subnet %s" % subnet[0])
            sess.execute("write memory")

    def __verifyUserSubnet(self):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Verify user subnet on %s" % self.sp_name[sp])
            response = sess.execute("show subnet configured")
            for subnet in self.user_subnets:
                if subnet[-1] == sp:
                    if 0 < self.vxoa_version <= 816:
                        assert_true(subnet[0] in response)
                    else:
                        if subnet[2] == 'enable':
                            assert_true(subnet[0] in response)

    def __modifyUserSubnet(self, sp, mod_key, mod_val):
        self.step.genStep("Modify user subnet %s on %s" % (mod_key, self.sp_name[sp]))
        for subnet in self.user_subnets:
            if subnet[-1] == sp:
                self.spsessions[sp].execute("subnet %s %s %s" % (subnet[0], mod_key, mod_val))

    def __deleteUserSubnet(self, sp):
        self.step.genStep("Delete user subnet on %s" % self.sp_name[sp])
        for subnet in self.user_subnets:
            if subnet[-1] == sp:
                self.spsessions[sp].execute("no subnet %s" % subnet[0])

    def __abortFlows(self):
        self.step.genStep('Stop existing flows: ping/iperf/tcpperf')
        pingAbort(self.tgs[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __sendFlow(self):
        self.__abortFlows()
        self.step.genStep('Send new flows with: ping/iperf/tcpperf')
        pinging(self.tgs[0], self.tgs[1])
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[1])
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[2])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __verifyPingFlow(self, sp, exp_tn='c2a'):
        # verify ping
        self.step.genStep('Verify ping flow on %s' % self.sp_name[sp])
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[sp],
                                                   expected=1,
                                                   ports=self.ports[0],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))

        # assert_true(self.flowscli.flows['Flows'][-1]['tunnel'] in self.exp_flow_status)
        assert_equal(str(self.flowscli.flows['Flows'][-1]['tunnel']).strip(), exp_tn)

    def __verifyIperfFlow(self, sp, exp_tn='c2a'):
        # verify iperf
        self.step.genStep('Verify iperf flow on %s' % self.sp_name[sp])
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[sp],
                                                   expected=1,
                                                   ports=self.ports[1],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))

        # assert_true(self.flowscli.flows['Flows'][-1]['tunnel'] in self.exp_flow_status)
        assert_equal(str(self.flowscli.flows['Flows'][-1]['tunnel']).strip(), exp_tn)

    def __verifyTcpperfFlow(self, sp, exp_tn='c2a'):
        # verify tcpperf
        self.step.genStep('Verify tcpperf flow on %s' % self.sp_name[sp])
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[sp],
                                                   expected=1,
                                                   ports=self.ports[2],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))

        # assert_true(self.flowscli.flows['Flows'][-1]['tunnel'] in self.exp_flow_status)
        assert_equal(str(self.flowscli.flows['Flows'][-1]['tunnel']).strip(), exp_tn)

    def test_PeerPriorityFeatureTestingForMultipleHubsLowestPriority(self):
        # Config System Optimization
        self.__configSystemOptimization()
        # Config Lan Side Route
        self.__configLanSideRoute(0)
        # Config Tunnels
        self.__configTunnels()
        # Enable Subnet Sharing
        self.__configSubnetSharing('enable')
        # Config user subnets
        self.__configUserSubnets()
        # Verify user subnets
        self.__verifyUserSubnet()
        # Config Peer Priority
        self.__configPeerPriority(0, 0)
        # Send flows
        self.__sendFlow()
        # Verify flows go through tunnel c2a
        self.__verifyTcpperfFlow(0, 'c2a')
        self.__verifyPingFlow(0, 'c2a')
        self.__verifyIperfFlow(0, 'c2a')
        # Abort traffiic
        self.__abortFlows()
        # admin down tunnel c2a
        self.__adminUpDownTunnels(0, self.tn_down_up[0], 'down')
        # Send flows
        self.__sendFlow()
        # Verify flows go through tunnel c2b
        # tcpperf have 3 retries failed(3 seconds interval) so should be 4 flows
        self.__verifyTcpperfFlow(0, 'c2b')
        # ping go out tunnel come back pass-through so should be 2 flows
        self.__verifyPingFlow(0, 'c2b')
        self.__verifyIperfFlow(0, 'c2b')
        # Abort traffiic
        self.__abortFlows()
        # admin up tunnel c2a
        self.__adminUpDownTunnels(0, self.tn_down_up[0], 'up')
        # Send flows
        self.__sendFlow()
        # Verify flows go through tunnel c2a
        self.__verifyTcpperfFlow(0, 'c2a')
        self.__verifyPingFlow(0, 'c2a')
        self.__verifyIperfFlow(0, 'c2a')
        # abort traffic
        self.__abortFlows()
        # Config Peer Priority
        self.__configPeerPriority(0, 1)
        # Send flows
        self.__sendFlow()
        # Verify flows go through tunnel c2b
        # tcpperf have 3 retries failed(3 seconds interval) so should be 4 flows
        # ping go out tunnel come back pass-through so should be 2 flows
        self.__verifyTcpperfFlow(0, 'c2b')
        self.__verifyPingFlow(0, 'c2b')
        self.__verifyIperfFlow(0, 'c2b')
        # Abort traffiic
        self.__abortFlows()
        # admin down tunnel c2b
        self.__adminUpDownTunnels(0, self.tn_down_up[1], 'down')
        # Send flows
        self.__sendFlow()
        # Verify flows go through tunnel c2a
        self.__verifyTcpperfFlow(0, 'c2a')
        self.__verifyPingFlow(0, 'c2a')
        self.__verifyIperfFlow(0, 'c2a')
        # Abort traffiic
        self.__abortFlows()
        # admin up tunnel c2b
        self.__adminUpDownTunnels(0, self.tn_down_up[1], 'up')
        # Send flows
        self.__sendFlow()
        # Verify flows go through tunnel c2b
        # tcpperf have 3 retries failed(3 seconds interval) so should be 4 flows
        # ping go out tunnel come back pass-through so should be 2 flows
        self.__verifyTcpperfFlow(0, 'c2b')
        self.__verifyPingFlow(0, 'c2b')
        self.__verifyIperfFlow(0, 'c2b')
        # abort traffic
        self.__abortFlows()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.__abortFlows()
            resetTunnel(self.spsessions, self.sps)
            # Config System Optimization
            self.__configSystemOptimization('enable')
            for sp,sess in enumerate(self.spsessions):
                self.__deletePeerPriority(sp)
                self.__deleteUserSubnet(sp)
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)