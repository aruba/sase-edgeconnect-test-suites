import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.tcpfailover,
    pytest.mark.TestTcpfailoverFailStick
]
class TestTcpfailoverFailStick(FlowsHelpers, TestCase):
    """
    vxoa-3106:Verify TCP flows can failover to new tunnel and stick (fail-stick) to the failover tunnel
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tnames = [self.drive_data['client_tunnels'], self.drive_data['server_tunnels']]
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.failure_action = self.drive_data['failure_action']
        
    def sendFlows(self, interval=60):
        sendTrafficsOnPortsByTcpPerf(self.tgs[3], self.tgs[1], self.port)
        self.step.genInfo("Wait for %s seconds." % interval)
        time.sleep(interval)
    
    def abortFlows(self):
        abortSendTrafficsByTcpPerf(self.tgs[3], self.tgs[1])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        
    def test_TcpfailoverFailStick(self):
        self.step.genStep("Set 'Flows and tunnel failure' with value 'fail-stick'.")
        self.step.genStep("Ensure default route policy is in use.")
        self.step.genStep("Enable option 'Use shared subnet information'.")
        self.step.genStep("Create 2 tunnels between appliances.")
        self.test_tgs = [[[self.tgs[0], self.tgs[2]], [self.tgs[1], self.tgs[3]]],
                        [[self.tgs[2], self.tgs[0]], [self.tgs[3], self.tgs[1]]]]
        for i,spsession in enumerate(self.spsessions):
            printCliError(spsession.execute("system dpc tunnel-fail-behavior %s" % self.failure_action[1]))
            deleteRoutePolicies(spsession)
            printCliError(spsession.execute("system auto-subnet enable"))
            for j in range(2):
                printCliError(spsession.execute("interface tunnel %s create %s %s 32 auto udp" % (self.tnames[i][j], self.test_tgs[i][j][0]['app_ip'], self.test_tgs[i][j][1]['app_ip'])))
                printCliError(spsession.execute("interface tunnel %s admin up" % self.tnames[i][j]))
        
        self.step.genStep("Verify tunnels are up.")
        assert_true(self.verifyTunnelUp(self.tnames[0][0]))
        assert_true(self.verifyTunnelUp(self.tnames[0][1]))
        
        self.step.genStep("Send tcp traffic from tga2 to tgb2 and use tunnel '%s/%s'." % (self.tnames[0][1], self.tnames[1][1]))
        self.expFlows = [[[self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[0][1]]], 
                         [[self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[1][1]]]]
        for other_app in ['no', 'yes']:
            assert_true(self.verifyFlowsCount(expected=0, other_app=other_app, ports=self.port))
        self.sendFlows()
        for i,other_app in enumerate(['no', 'yes']):
            assert_true(self.verifyFlowsCount(expected=1, other_app=other_app, ports=self.port))
            assert_true(assertRecordsEqual(self.flows, self.expFlows[i]), "act: %s, exp: %s." % (self.flows, self.expFlows[i]))
        
        self.step.genStep("Admin tunnel %s to down." % self.tnames[0][1])
        printCliError(self.spsessions[0].execute("interface tunnel %s admin down" % self.tnames[0][1]))
        
        self.step.genStep("Wait for 10 seconds.")
        time.sleep(10)
        
        self.step.genStep("Verify TCP flow fails over to another tunnel '%s/%s'." % (self.tnames[0][0], self.tnames[1][0]))
        self.expFlows = [[[self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[0][0]]], 
                         [[self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[1][0]]]]
        for i,other_app in enumerate(['no', 'yes']):
            assert_true(self.verifyFlowsCount(expected=1, other_app=other_app, ports=self.port))
            assert_true(assertRecordsEqual(self.flows, self.expFlows[i]), "act: %s, exp: %s." % (self.flows, self.expFlows[i]))
        
        self.step.genStep("Admin tunnel %s to up again." % self.tnames[0][1])
        printCliError(self.spsessions[0].execute("interface tunnel %s admin up" % self.tnames[0][1]))
        
        self.step.genStep("Wait for 1 minute.")
        time.sleep(60)
        
        self.step.genStep("Verify TCP flow sticks to the failover tunnel '%s/%s'." % (self.tnames[0][0], self.tnames[1][0]))
        self.expFlows = [[[self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[0][0]]],
                         [[self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[1][0]]]]
        for i,other_app in enumerate(['no', 'yes']):
            assert_true(self.verifyFlowsCount(expected=1, other_app=other_app, ports=self.port))
            assert_true(assertRecordsEqual(self.flows, self.expFlows[i]), "act: %s, exp: %s." % (self.flows, self.expFlows[i]))
            
    def tearDown(self):
        try:
            self.abortFlows()
            clearAllTgInfos(self.tgs)
            deleteTunnel(self.spsessions)
            for spsession in self.spsessions:
                printCliError(spsession.execute("system dpc tunnel-fail-behavior %s" % self.failure_action[0]))
                spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
