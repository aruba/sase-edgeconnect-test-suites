import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_peer_priority,
    pytest.mark.peer_priority,
    pytest.mark.TestPeerPriorityFeatureTestingForMultipleHubsLocalPreference
]
class TestPeerPriorityFeatureTestingForMultipleHubsLocalPreference(TestCase):
    """
    vxoa-3824:Peer Priority feature testing for multiple hubs - Local Preference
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
        self.tgs_name = ['tgc', 'tga', 'tgb']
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
        self.tga_subnet = re.findall(r'.*\.', self.tgs[1]['datapath_ip'])[0] + '0/24'
        self.user_subnets = [
            # [Subnet/Mask, Metric, Is Local, Advertise to Peers, Exclude, Comment, Appliance]
            [self.tga_subnet, 50, 'enable', 'enable', 'disable', '', 0],
            [self.tga_subnet, 50, 'enable', 'enable', 'disable', '', 2]
        ]
        # modify user subnet
        self.mod_subnets = [
            ['metric', 40],
            ['metric', 50],
            ['metric', 60]
        ]
        # peer priority list
        self.peer_list = [
            [self.sps[1]['name'], random.randint(1, 1023)],
            [self.sps[2]['name'], random.randint(1, 1023)]
        ]
        # default ports for testing
        self.ports = [['0'], ['5001'], ['2153']]
        # flows
        self.flowscli = FlowsCli()
        # expected flow status
        self.exp_flow_status = ['c2a', 'pass-through', 'None','c2b']  #/flow c2b added as flow is expected on this overlay tunnel
        # add lan side route for ppa-spc tgc
        self.tgc_subnet = re.findall(r'.*\.', self.tgs[0]['datapath_ip'])[0] + '0/24'
        self.tgc_datapath = re.findall(r'.*\.', self.tgs[0]['datapath_ip'])[0] + '0 /24'
        self.tgc_nexthop = self.tb_para['VR1_G1']
        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")

    def __configSystemOptimization(self, status='disable'):
        for sp,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'IP Id auto optimization' and 'TCP auto optimization' on %s" % (status,self.sp_name[sp]))
            sess.execute('system auto-ipid %s' % status)
            sess.execute('system auto-syn  %s' % status)
            sess.execute("write memory")

    def __configLanSideRoute(self, sp=2):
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

    def __configPeerPriority(self, sp):
        self.step.genStep("Configure Peer Priority List on %s" % self.sp_name[sp])
        for pl in self.peer_list:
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
                        sess.execute("subnet %s" % subnet[0])
                        sess.execute("subnet %s advertize %s" % (subnet[0], subnet[3]))
                        sess.execute("subnet %s exclude %s" % (subnet[0], subnet[4]))
                        sess.execute("subnet %s comment '%s'" % (subnet[0], subnet[5]))
                    else:
                        # Manually added routes that not advertised to peer are considered as local on 8.1.7+.
                        if subnet[2].strip() == 'disable':
                            sess.execute("no subnet %s" % subnet[0])
                        else:
                            sess.execute("subnet %s metric %s" % (subnet[0], subnet[1]))
                            sess.execute("subnet %s" % subnet[0])
                            sess.execute("subnet %s advertize %s" % (subnet[0], subnet[2]))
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
        time.sleep(5)
        self.step.genStep('Send new flows with: ping/iperf/tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[2])
        pinging(self.tgs[0], self.tgs[1])
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[1])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __verifyFlow(self, sp):
        self.step.genStep('Verify flows on %s' % self.sp_name[sp])
        # tcpperf
        self.step.genStep('Verify tcpperf flow on %s' % self.sp_name[sp])
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[sp],
                                                   expected=1,
                                                   ports=self.ports[2],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))

        assert_true(self.flowscli.flows['Flows'][-1]['tunnel'] in self.exp_flow_status)

        self.step.genStep('Verify ping flow on %s' % self.sp_name[sp])    #sequence changed to test the traffic verification
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[sp],
                                                   expected=1,
                                                   ports=self.ports[0],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))

        assert_true(self.flowscli.flows['Flows'][-1]['tunnel'] in self.exp_flow_status)

        # iperf
        self.step.genStep('Verify iperf flow on %s' % self.sp_name[sp])
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[sp],
                                                   expected=1,
                                                   ports=self.ports[1],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))

        assert_true(self.flowscli.flows['Flows'][-1]['tunnel'] in self.exp_flow_status)

        # ping


    def test_PeerPriorityFeatureTestingForMultipleHubsLocalPreference(self):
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
        time.sleep(15)
        self.__verifyUserSubnet()
        # Send flow
        self.__sendFlow()
        time.sleep(15)
        # Verify flow
        self.__verifyFlow(0)
        # Modify user subnet and then send and verify flow
        for mod in self.mod_subnets:
            # Modify user subnet
            self.__modifyUserSubnet(0, mod[0], mod[1])
            # Send flow
            self.__sendFlow()
            time.sleep(10)
            # Verify flow
            self.__verifyFlow(0)
        # Config Peer Priority
        self.__configPeerPriority(0)
        # Send flow
        self.__sendFlow()
        time.sleep(15)
        # Verify flow
        self.__verifyFlow(0)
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