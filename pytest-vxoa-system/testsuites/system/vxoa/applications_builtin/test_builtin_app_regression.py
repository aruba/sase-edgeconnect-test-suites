import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.applications_builtin,
    pytest.mark.test_builtin_app_regression
]
class TestBuiltinAppRegression(FlowsHelpers, TestCase):
    """
    Verify Built In Application using traffic flows.
    author: ekundel
    Testlink: vxoa-2901, vxoa-2903
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.app = self.drive_data['app_and_port'][0]
        self.port = self.drive_data['app_and_port'][1]
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tgs = createAllTgInfos()
        # compare current appliance version
        self.beyond817 = compareApplianceVersion(self.spsession, '8.1.7')
        self.beyond815 = compareApplianceVersion(self.spsession, '8.1.5')
        self.beyond9520 = compareApplianceVersion(self.spsession, (lab_credentials.get('ip_0441')))
        
    def test_BuiltinAppRegression(self):
        sp_version = getApplianceVersion(self.spsession, ret='first_4d_int')
        self.step.genStep("Add 2 new Route Policy rules")
        deleteRoutePolicies(self.spsession)
        self.tunnel = getTunnelInfo(self.spsession)['name']
        self.spsession.execute("route-map map1 10 match protocol ip any any app %s" % self.app)
        self.spsession.execute("route-map map1 10 set tunnel %s" % self.tunnel)
        self.spsession.execute("route-map map1 20 match protocol tcp any any any 667")
        self.spsession.execute("route-map map1 20 set pass-through unshaped")
            
        self.step.genStep("Current Flows Page")
        assert_true(self.verifyFlowsCount(loops=120,expected=0, ports=[self.port, '667']))
        self.step.genStep("Start 2 traffic")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port, '667'])
        self.step.genStep("Get data from flow table")
        assert_true(self.verifyFlowsCount(2, ports=[self.port, '667']))
        actual_flow = self.getFlows([3,17,26,27], ports=[self.port, '667'])
        if self.beyond817 or sp_version == 0:
            """
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['tcp:667', '667', 'tcp', 'pass-through-unshaped']]
            """
            out_bound_tunnel = 'pass-through-unshaped'
            for num, flowDetails in enumerate(actual_flow):
                if out_bound_tunnel in flowDetails[3]:
                    flowDetails[3] = out_bound_tunnel
            expect_flow = [[self.app, self.port, 'tcp', self.tunnel],
                           ['tcp:667', '667', 'tcp', 'pass-through-unshaped']]
            # if self.beyond9520:
            #     # Modifying as per kennedy's comment on VXOA-77055: Enforce Return Path is set as "Priority in Map" for outbound flow
            #     expect_flow = [[self.app, self.port, 'tcp', self.tunnel],
            #                    ['tcp:667', '667', 'tcp', self.tunnel]]
        elif self.beyond815:
            """
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['unknown', '667', 'tcp', 'pass-through-unshaped']]
            or
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['Unknown', '667', 'tcp', 'pass-through-unshaped']]
            """
            for num,flowDetails in enumerate(actual_flow):
                if flowDetails[0].lower() == 'unknown':
                    flowDetails[0] = flowDetails[0].lower()
            expect_flow = [[self.app, self.port, 'tcp', self.tunnel], ['unknown', '667', 'tcp', 'pass-through-unshaped']]
        else:
            expect_flow = [[self.app, self.port, 'tcp', self.tunnel], ['unassigned', '667', 'tcp', 'pass-through-unshaped']]
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        assert_true(assertRecordsEqual(actual_flow, expect_flow))
        
    def tearDown(self):
        try:
            self.step.genStep("Cleanup")
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            clearAllTgInfos(self.tgs)
            deleteRoutePolicies(self.spsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
