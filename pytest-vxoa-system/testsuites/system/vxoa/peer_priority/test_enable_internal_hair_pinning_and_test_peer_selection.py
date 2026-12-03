import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_peer_priority,
    pytest.mark.peer_priority,
    pytest.mark.TestEnableInternalHairPinningAndTestPeerSelection
]
class TestEnableInternalHairPinningAndTestPeerSelection(TestCase):
    """
    vxoa-3936:Enable internal hair pinning and test the peer selection
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # appliances vxa is hub, vxb,vxc are spokes.
        self.sp_name = ['vxa', 'vxb', 'vxc']
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]
        for i, sp in enumerate(self.sps):
            self.step.genInfo('%s: %s' % (self.sp_name[i], sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # tgs
        self.tgs_name = ['tgb', 'tgc']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # vxa bvi0
        self.spa_bvi0 = self.tb_para['SP1_APPIP']
        # vxb wan0
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        # vxc wan0
        self.spc_wan0 = self.tb_para['SP3_APPIP']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2b', self.spa_bvi0, self.spb_wan0, 0],
            ['a2c', self.spa_bvi0, self.spc_wan0, 0],
            ['b2a', self.spb_wan0, self.spa_bvi0, 1],
            ['c2a', self.spc_wan0, self.spa_bvi0, 2]
        ]
        # verify tunnels
        self.exp_tn = [2, 1, 1]
        # subnets added by user on vxa
        self.tgb_subnet = re.findall(r'.*\.', self.tgs[0]['datapath_ip'])[0] + '0/24'
        self.tgc_subnet = re.findall(r'.*\.', self.tgs[1]['datapath_ip'])[0] + '0/24'
        self.user_subnets = [
            # [Subnet/Mask, Metric, Is Local, Advertise to Peers, Exclude, Comment, Appliance]
            [self.tgb_subnet, 50, 'disable', 'enable', 'disable', '', 0],
            [self.tgc_subnet, 50, 'disable', 'enable', 'disable', '', 0],
            [self.tgc_subnet, 50, 'enable', 'enable', 'disable', '', 2]
        ]
        # peer priority list
        self.prioritys = [random.randint(1, 49), random.randint(51, 1023)]
        self.peer_list = [
            # [Peer Name, Weight]
            [self.sps[1]['name'], self.prioritys[1], 0],
            [self.sps[2]['name'], self.prioritys[0], 0],

            [self.sps[1]['name'], self.prioritys[0], 1],
            [self.sps[2]['name'], self.prioritys[1], 1]
        ]
        # default ports for testing
        self.ports = [['0']]
        # flows
        self.flowscli = FlowsCli()
        # expected flow status
        self.exp_flow_status =['a2b', 'a2c', 'pass-through', 'None']
        # add lan side route for ppa-spc tgc
        self.tgc_datapath = re.findall(r'.*\.', self.tgs[1]['datapath_ip'])[0] + '0 /24'
        self.tgc_nexthop = self.tb_para['VR1_G1']
        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[2], "first_3d_int")

    def __configSystemOptimization(self, status='disable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'IP Id auto optimization' and 'TCP auto optimization' on %s" % (status,self.sp_name[sp]))
            sess.execute('system auto-ipid %s' % status)
            sess.execute('system auto-syn  %s' % status)

    def __configLanSideRoute(self, sp=2):
        self.step.genStep("Config Lan Side Route for tgc on ppa-vxc")
        if 0 < self.vxoa_version <= 816:
            self.spsessions[sp].execute('ip datapath route %s %s metric 10' % (self.tgc_datapath, self.tgc_nexthop))
        else:
            self.spsessions[sp].execute('subnet %s nexthop %s' % (self.tgc_subnet, self.tgc_nexthop))

    def __confgiHairPin(self, sp, status='enable'):
        self.step.genStep("Disable hair-pinning on all the other appliances")
        for num, sess in enumerate(self.spsessions):
            sess.execute("system int-hairpin disable")
            if num==sp:
                self.step.genStep("%s hair-pinning on %s" % (status, self.sp_name[sp]))
                sess.execute("system int-hairpin %s" % status)
                if status=='enable':
                    sess.execute("subnet 0.0.0.0/0")
                    sess.execute("subnet 0.0.0.0/0 advertize enable")
                else:
                    sess.execute("no subnet 0.0.0.0/0")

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
                    # add new one
                    if 0 < self.vxoa_version <= 816:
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

    def __deleteUserSubnet(self, sp):
        self.step.genStep("Delete user subnet on %s" % self.sp_name[sp])
        for subnet in self.user_subnets:
            if subnet[-1] == sp:
                self.spsessions[sp].execute("no subnet %s" % subnet[0])

    def __abortFlows(self):
        self.step.genStep('Stop existing ping flow(s)')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __sendFlow(self):
        self.__abortFlows()
        self.step.genStep('Send new ping flow')
        pinging(self.tgs[0], self.tgs[1])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __verifyFlow(self, sp, exp_num):
        # verify ping
        self.step.genStep('Verify ping flow on %s' % self.sp_name[sp])
        logger.info(self.tgs[1]['datapath_ip'])
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[sp],
                                                   expected=exp_num,
                                                   ports=self.ports[0],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))
        if exp_num == 2:
            for num in [-2, -1]:
                assert_true(self.flowscli.flows['Flows'][num]['tunnel'] in self.exp_flow_status)
        else:
            assert_equal(str(self.flowscli.flows['Flows'][-1]['tunnel']).strip(), self.exp_flow_status[3])
            # ping_flows = self.flowscli.getFlows(self.spsessions[sp], ports=self.ports[0])
            # assert_true(ping_flows['Flows'][-1]['tunnel'] in self.exp_flow_status)

    def test_EnableInternalHairPinningAndTestPeerSelection(self):
        # Config System Optimization
        self.__configSystemOptimization('enable')
        # Config Lan Side Route
        self.__configLanSideRoute()
        # Enable Subnet Sharing
        self.__configSubnetSharing('enable')
        # Config user subnets
        self.__configUserSubnets()
        # Config Tunnels
        self.__configTunnels()
        # Enable int hair-pin on vxa
        self.__confgiHairPin(0)
        # Verify user subnets
        self.__verifyUserSubnet()
        # Config Peer Priority
        self.__configPeerPriority(0,0)
        time.sleep(60)
        # Send flows
        self.__abortFlows()
        self.__sendFlow()
        time.sleep(15)
        # Verify two flows on vxa: a2b and a2c
        self.__verifyFlow(0, 2)
        # Abort traffiic
        self.__abortFlows()
        # Enable "is local" option for the added subnets
        for i in range(0, len(self.user_subnets)):
            self.user_subnets[i][2] = 'enable'
        # Config user subnets
        self.__configUserSubnets()
        # Verify user subnets
        time.sleep(30)
        self.__verifyUserSubnet()
        # Send flows
        self.__sendFlow()
        time.sleep(15)
        # Verify flow on vxa: should be an outbound flow with outbound TX action pass-through
        self.__verifyFlow(0, 2)   #expected flows changed to 2
        # abort traffic
        self.__abortFlows()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.__abortFlows()
            self.__confgiHairPin(0,'disable')
            resetTunnel(self.spsessions, self.sps)
            for sp, sess in enumerate(self.spsessions):
                self.__deletePeerPriority(sp)
                self.__deleteUserSubnet(sp)
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)