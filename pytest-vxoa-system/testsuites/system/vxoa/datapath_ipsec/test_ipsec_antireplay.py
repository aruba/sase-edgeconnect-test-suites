import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec,
    pytest.mark.systemtest_vxoa_ipsec_mini_reg,
    pytest.mark.datapath_ipsec,
    pytest.mark.test_ipsec_antireplay
]
class TestIPSecAntiReplay(FlowsHelpers, TestCase):
    """
    vxoa-3017:configure IPSec anti-replay
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Login to tg1 & tg2
        self.tgs = createAllTgInfos()
        self.tunnels = [getTunnelInfo(x)['name'] for x in self.spsessions]
        self.anti_replay_orig = self.__getAntiReplay()

    def __enableLocalSubnet(self):
        # Enable subnet sharing for optimized-flows
        self.step.genStep("Enable subnet sharing for appliances")
        self.spsessions[0].execute("system auto-tunnel enable")
        self.spsessions[0].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan  enable")
        self.spsessions[0].execute("wr m")
        self.spsessions[1].execute("system auto-tunnel enable")
        self.spsessions[1].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan  enable")
        self.spsessions[1].execute("wr m")

    def __getAntiReplay(self):
        response = self.spsessions[0].execute("show tunnel %s configured" % self.tunnels[0])
        anti_replay = re.findall(r'IPSec Replay Window:\s+(.*)', response)[0].strip()
        self.step.genInfo("Anti replay window: %s." % anti_replay)
        return anti_replay
    
    def __configIPSecAntiReplay(self, anti_replay):
        for i,sess in enumerate(self.spsessions):
            self.step.genStep('Configure Tunnel Anti-replay Window (%s)' % self.sps[i]['mgmt_addr'])
            printCliError(sess.execute("interface tunnel %s ipsec replay-check-window %s" % (self.tunnels[i], anti_replay)))
        assert_equal(anti_replay, self.__getAntiReplay())
        
    def __verifyFlow(self):
        self.step.genStep("Verify flow is empty.")
        ports = [str(random.randint(1000, 5000))]
        for other_app in ['no', 'yes']:
            assert_true(self.verifyFlowsCount(expected=0, other_app=other_app, ports=ports))
        self.step.genStep('Send tcp traffic and verify flow is displayed.')
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ports)
        time.sleep(2)
        for i, other_app in enumerate(['no', 'yes']):
            assert_true(self.verifyFlowsCount(expected=1, other_app=other_app, ports=ports))
            tunnel = self.flows[0][3]
            self.step.genInfo('Flow tunnel: %s (%s)' % (tunnel, self.sps[i]['mgmt_addr']))
            assert_equal(tunnel, self.tunnels[i])
        self.step.genStep('Stop flow')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        
    def test_IPSecAntiReplay(self):
        self.__enableLocalSubnet()
        time.sleep(5)
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        self.step.genStep('Configure anti-replay using %s' % self.drive_data['anti_replay'][0])
        self.__configIPSecAntiReplay(self.drive_data['anti_replay'][0])
        time.sleep(5)
        self.step.genStep('Verify the flow is optimized')
        self.__verifyFlow()
        self.step.genStep('Configure anti-replay using %s' % self.drive_data['anti_replay'][1])
        self.__configIPSecAntiReplay(self.drive_data['anti_replay'][1])
        self.step.genStep('Verify the flow is optimized')
        self.__verifyFlow()
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            clearAllTgInfos(self.tgs)
            self.__configIPSecAntiReplay(self.anti_replay_orig)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
