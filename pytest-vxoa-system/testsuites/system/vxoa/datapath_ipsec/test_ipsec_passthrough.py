import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec,
    pytest.mark.systemtest_vxoa_ipsec_mini_reg,
    pytest.mark.datapath_ipsec,
    pytest.mark.test_ipsec_passthrough
]
class TestIPSecDownTunnelPassThrough(FlowsHelpers, TestCase):
    """
    vxoa-3018:pass through traffic when tunnel down
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tgs = createAllTgInfos()
        
    def __configRoutePolicies(self, fallback):
        self.step.genStep('Configure Route Policies')
        deleteRoutePolicies(self.spsession)
        self.step.genStep('Add a rule with fallback %s' % fallback)
        printCliError(self.spsession.execute("route-map map1 10 match protocol ip any any"))
        printCliError(self.spsession.execute("route-map map1 10 set auto-optimize if-down %s" % fallback))
        
    def __verifyFlow(self, fallback):
        self.spsession.execute('active-flows reset-all')
        time.sleep(5)
        self.step.genStep('Send tcp traffic and verify flow is displayed')
        port = [str(random.randint(1000,5000))]
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], port)
        time.sleep(2)
        assert_true(self.verifyFlowsCount(1, ports=port))
        self.step.genInfo('Flow table: %s' % self.flows)
        flow = self.flows[0][3]
        if fallback in flow:
            flow = fallback
        assert_equal(flow, fallback)
        self.step.genStep('Stop flow')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

    def test_IPSecDownTunnelPassThrough(self):
        self.step.genStep('Bring down the tunnel')
        genAppAlarm(self.spsession, 'add')
        self.step.genStep('Configure Route Policies using %s' % self.drive_data['fallback'][0])
        self.__configRoutePolicies(self.drive_data['fallback'][0])
        self.step.genStep('Verify the flow is %s' % self.drive_data['fallback'][0])
        self.__verifyFlow(self.drive_data['fallback'][0])
        self.step.genStep('Configure anti-replay using %s' % self.drive_data['fallback'][1])
        self.__configRoutePolicies(self.drive_data['fallback'][1])
        self.step.genStep('Verify the flow is %s' % self.drive_data['fallback'][1])
        self.__verifyFlow(self.drive_data['fallback'][1])
        
    def tearDown(self):
        try:
            deleteRoutePolicies(self.spsession)
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            genAppAlarm(self.spsession, 'remove')
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            #time.sleep(30)
            self.spsession.execute("write memory")
            self.spsession.close()
