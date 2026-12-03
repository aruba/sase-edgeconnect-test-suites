import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.applications_uda,
    pytest.mark.test_uda_regression
]
class TestUdaRegression(FlowsHelpers, TestCase):
    """
    Verify User Defined Applications using traffic flows.
    author: ekundel
    Testlink: vxoa-2900, vxoa-2905
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.app_name = self.drive_data['app_name'][0]
        self.app = self.drive_data['app_and_port'][0]
        self.port = self.drive_data['app_and_port'][1]
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tgs = createAllTgInfos()
        # compare current appliance version
        self.beyond818 = compareApplianceVersion(self.spsession, '8.1.8')
        self.beyond817 = compareApplianceVersion(self.spsession, '8.1.7')
        self.beyond815 = compareApplianceVersion(self.spsession, '8.1.5')

    def test_UdaRegression(self):
        sp_version = getApplianceVersion(self.spsession, ret='first_4d_int')
        #self.step.genStep("Remove all UDAs if needed before adding")
        #self.spsession.execute("no application 100")
        self.step.genStep("Create a UDA")
        self.__configUDAByOrchestratorRESTAPI(state="enable",dst_port=self.port,name=[self.app_name])
        #self.spsession.execute("application 100 %s protocol tcp src-ip any src-port any dst-ip any dst-port %s" % (self.app_name, self.port))
        self.step.genStep("Add 2 new Route Policy rules")
        deleteRoutePolicies(self.spsession)
        self.tunnel = getTunnelInfo(self.spsession)['name']
        self.spsession.execute("route-map map1 10 match app %s" % self.app_name)
        self.spsession.execute("route-map map1 10 set tunnel %s" % self.tunnel)
        self.spsession.execute("route-map map1 20 match protocol tcp any any any 667")
        self.spsession.execute("route-map map1 20 set pass-through unshaped")
        time.sleep(60)
        self.step.genStep("Current Flows Page")
        assert_true(self.verifyFlowsCount(loops=120,expected=0,ports=[self.port, '667']))
        self.step.genStep("Start 2 traffic")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port, '667'])
        self.step.genStep("Get data from flow table")
        assert_true(self.verifyFlowsCount(2,ports=[self.port, '667']))
        actual_flow = self.getFlows([3,17,26,27],ports=[self.port, '667'])
        if self.beyond818 or sp_version == 0:
            """
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['tcp:667', '667', 'tcp', 'pass-through-unshaped']]
            """
            out_bound_tunnel = 'pass-through-unshaped'
            for num, flowDetails in enumerate(actual_flow):
                if out_bound_tunnel in flowDetails[3]:
                    flowDetails[3] = out_bound_tunnel
            flow_app = 'tcp:%s' % self.port
            uda_name = "myuda"
            #expect_flow = [['tcp:667', '667', 'tcp', 'pass-through-unshaped'], [flow_app, self.port, 'tcp', self.tunnel]]
            expect_flow = [['tcp:667', '667', 'tcp', 'pass-through-unshaped'], [uda_name, self.port, 'tcp', self.tunnel]]
        elif self.beyond817:
            """
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['tcp:667', '667', 'tcp', 'pass-through-unshaped']]
            """
            out_bound_tunnel = 'pass-through-unshaped'
            for num, flowDetails in enumerate(actual_flow):
                if out_bound_tunnel in flowDetails[3]:
                    flowDetails[3] = out_bound_tunnel
            expect_flow = [['tcp:667', '667', 'tcp', 'pass-through-unshaped'],[self.app.lower(), self.port, 'tcp', self.tunnel]]
        elif self.beyond815:
            """
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['unknown', '667', 'tcp', 'pass-through-unshaped']]
            or
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['Unknown', '667', 'tcp', 'pass-through-unshaped']]
            """
            for num,flowDetails in enumerate(actual_flow):
                flowDetails[0] = flowDetails[0].lower()
            expect_flow = [[self.app.lower(), self.port, 'tcp', self.tunnel], ['unknown', '667', 'tcp', 'pass-through-unshaped']]
        else:
            expect_flow = [[self.app.lower(), self.port, 'tcp', self.tunnel], ['unassigned', '667', 'tcp', 'pass-through-unshaped']]
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        assert_true(assertRecordsEqual(actual_flow, expect_flow))

    def __configUDAByOrchestratorRESTAPI(self, state='enable',name=["myUda"],confidence="100",protocol="tcp",src_port="any",dst_port="any",id="1"):
        #self.step.genStep('%s %s different user defined applications by Orchestrator REST APIs' % (uda_act, uda_cnt))
        for uda in name:
            if state == 'enable':
                uda_data = {
                    "appType": 6,
                    "id": id,
                    "name": uda,
                    "description": "",
                    "confidence": confidence,
                    "disabled": False,
                    "protocol": protocol,
                    "either_port": "",
                    "src_port": src_port,
                    "dst_port": dst_port,
                    "either_ip": "",
                    "src_ip": "",
                    "dst_ip": "",
                    "either_dns": "",
                    "src_dns": "",
                    "dst_dns": "",
                    "either_geo": "",
                    "src_geo": "",
                    "dst_geo": "",
                    "either_service": "",
                    "src_service": "",
                    "dst_service": "",
                    "vlan": "",
                    "dscp": ""
                }
                postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % id, uda_data)

            else:
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % id)
            time.sleep(2)
        self.step.genStep("Sleep 60 seconds to sync uda to appliances")
        time.sleep(60)
        
    def tearDown(self):
        try:
            self.step.genStep("Cleanup")
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            clearAllTgInfos(self.tgs)
            deleteRoutePolicies(self.spsession)
            #self.spsession.execute("no application 100")
            self.__configUDAByOrchestratorRESTAPI(state="disable")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
