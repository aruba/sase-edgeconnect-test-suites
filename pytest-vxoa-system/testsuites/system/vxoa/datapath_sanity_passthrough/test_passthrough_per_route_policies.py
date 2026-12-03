import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_passthrough,
    pytest.mark.TestPassthroughPerRoutePolicies
]
class TestPassthroughPerRoutePolicies(TestCase):
    """
    vxoa-3547:PT Datapath - per route policy
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan = self.tb_para['SP1_APPIP']
        self.spb_wan = self.tb_para['SP2_APPIP']
        self.tunnels = [
            [self.spa_wan, self.spb_wan]
        ]
        self.preshared_key = "%s-%s-%s" % (lab_credentials.get('ipsec_psk'), self.spa_wan, self.spb_wan)
        self.routeMaps = [
            # [priority, Match Criteria, Destination, Fallback]
            [1000, 'any', 'pass-through shaped', ''],
            [2000, 'any', 'pass-through unshaped', ''],
            [3000, 'any', 'auto-optimize', 'pass-through']
        ]
        self.exp_pt = [
            ['through'],
            ['pass-through-unshaped'],
            ['pass-through-unshaped', 'tunnel_1']
        ]

        # self.exp_pt = [
        #     ['Passthrough'],
        #     ['pass-through-unshaped'],
        #     ['pass-through-unshaped', 'tunnel_1']
        # ]
        self.other_app = 'no'

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def __enableLocalSubnets(self, status='enable'):
        self.step.genStep("%s 'Use shared subnet information' and 'Automatically include local subnets'" % status)
        for sess in self.spsessions:
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def __configTunnels(self):
        # On both appliances spa and spb, create tunnel for wan
        deleteTunnel(self.spsessions)
        self.step.genStep("On both appliances spa and spb, create tunnels")
        for i, sess in enumerate(self.spsessions):
            for j,tn in enumerate(self.tunnels):
                a0 = tn[0] if i == 0 else tn[1]
                b0 = tn[1] if i == 0 else tn[0]
                tt = "interface tunnel tunnel_%s" % (j+1)
                sess.execute("%s create %s %s 32 auto gre" % (tt, a0, b0))
                sess.execute("%s ipsec enable preshared-key %s" % (tt,self.preshared_key))
                sess.execute("%s admin up" % tt)
        # Tunnels are created and up/active
        exp_tn = len(self.tunnels)
        self.step.genStep("Verify %s tunnels are created and up/active." % exp_tn)
        for sess in self.spsessions:
            count = 0
            for i in range(30):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count >= exp_tn:
                    break
                time.sleep(10)
            #assert_equal(count, exp_tn)
            assert(count >= exp_tn)

    def __configRoutePolicies(self, rp):
        for i,sess in enumerate(self.spsessions):
            sp = 'spa' if i==0 else 'spb'
            self.step.genStep('Delete all Route Policies on %s.' % sp)
            deleteRoutePolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get %s version: %s' % (sp, sp_version))
            self.step.genStep('Add new Route Policies on %s.' % sp)
            route_idx = 'route-map map1 %s ' % rp[0]
            if sp_version == '8.0':
                route_mat = "match protocol ip any-ipv4 any-ipv4 app %s dscp any vlan any" % rp[1]
            else:
                route_mat = "match matchstr %s" % rp[1]
            route_dst = 'set %s ' % rp[2]
            route_fb = "if-down %s" % rp[3] if rp[3] else ""
            sess.execute(route_idx + 'comment ""')
            sess.execute(route_idx + route_mat)
            sess.execute(route_idx + route_dst + route_fb)
            sess.execute(route_idx + route_dst + route_fb)
            sess.execute('show route-map map1')

    def __sendFlow(self):
        self.step.genStep('Send traffic from tga to tgb with ping')
        self.step.genInfo('Use ping instead of tcpperf which can verify the flow changes in auto-optimize')
        self.step.genInfo('tga:%s' % self.tgs[0])
        self.step.genInfo('tgb:%s' % self.tgs[1])
        pinging(self.tgs[0], self.tgs[1])

    def __verifyFlow(self, spsession, test_scenario):
        beyond_819 = compareApplianceVersion(spsession, '8.1.9')
        if not beyond_819 and test_scenario == 2:
            self.step.genStep('Verify traffic goes out pass-through first, then goes out via wan tunnel if exist.')
            assert_true(self.fCli.verifyFlowsCount(spsession, expected=2, loops=10, interval=10, ports=['0']))
            self.step.genInfo('Matched flows: %s' % self.fCli.flows)
            assert_equal(self.fCli.flows['Flows'][0]['tunnel'], self.exp_pt[2][0])
            assert_equal(self.fCli.flows['Flows'][1]['tunnel'], self.exp_pt[2][1])
            self.step.genStep('Sleep 30 seconds.')
            time.sleep(30)
        assert_true(self.fCli.verifyFlowsCount(spsession, expected=1, src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip'], loops=10, interval=10, ports=['0']))
        self.step.genInfo('Matched flows: %s' % self.fCli.flows)
        self.step.genStep('Verify traffic goes out: %s' % self.exp_pt[test_scenario][-1])
        #assert_equal(self.fCli.flows['Flows'][0]['tunnel'], self.exp_pt[test_scenario][-1])
        assert(self.exp_pt[test_scenario][-1] in self.fCli.flows['Flows'][0]['tunnel'])

    def test_PassthroughPerRoutePolicies(self):
        # Erase network memory
        self.__systemNetworkMemoryErase()
        # Enable 'Automatically include local subnets'
        self.__enableLocalSubnets('enable')
        # Config Tunnels
        self.__configTunnels()
        # Test scenarios: passthrough shaped / pass-through unshaped / auto-optimize
        for test_scenario in range(3):
            self.step.genStep("Test scenario %s: %s" % (test_scenario + 1, self.routeMaps[test_scenario][2]))
            # Config Route Policies:
            self.__configRoutePolicies(self.routeMaps[test_scenario])
            time.sleep(60)
            # Send Traffic
            self.__sendFlow()
            # Verify Traffic
            self.__verifyFlow(self.spsessions[0], test_scenario)
            # Abort Traffic
            pingAbort(self.tgs[0])
            # Sleep 5 seconds
            time.sleep(5)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)
            # remove route/qos policies before reset tunnel
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
            # reset tunnel will fail if tunnel is in use
            resetTunnel(self.spsessions, self.sps)
            self.__enableLocalSubnets('disable')
            for sess in self.spsessions:
                sess.execute("no shaper inbound wan")
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)