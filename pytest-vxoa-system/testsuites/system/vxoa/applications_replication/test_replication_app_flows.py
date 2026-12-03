import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.applications_replication,
    pytest.mark.test_replication_app_flows
]
class TestReplicationAppFlows(FlowsHelpers, TestCase):
    """
    Verify the replication app flows
    author: ekundel
    Testlink: vxoa-3057
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tgs = createAllTgInfos()
        
    def test_ReplicationAppFlows(self):
        self.step.genStep("Configure Route Policies")
        deleteRoutePolicies(self.spsession)
        self.tunnel_name = getTunnelInfo(self.spsession)['name']
        for i,port in enumerate(self.drive_data['ports']):
            self.spsession.execute("route-map map1 %s match protocol tcp any any any %s" % ((i+1)*10, port))
            self.spsession.execute("route-map map1 %s set tunnel %s" % ((i+1)*10, self.tunnel_name))
        self.step.genStep("Navigate to Current Flows page")
        assert_true(self.verifyFlowsCount(loops=120,expected=0,ports=self.drive_data['ports']))
        self.step.genStep("Start TCP traffic")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.drive_data['ports'])
        self.step.genStep("Get data from flow table")
        assert_true(self.verifyFlowsCount(len(self.drive_data['ports']),ports=self.drive_data['ports']))
        actual_flow = self.getFlows([3,17,26,27],ports=self.drive_data['ports'])
        expect_flow = []
        for ap,pt in zip(self.drive_data['applications'], self.drive_data['ports']):
            expect_flow.append([ap, pt, 'tcp', self.tunnel_name])
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        assert_true(assertRecordsEqual(actual_flow, expect_flow))
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            deleteRoutePolicies(self.spsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
