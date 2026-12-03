import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.subinterfaces,
    pytest.mark.TestStaticRoutePoliciesTunnels
]
class TestStaticRoutePoliciesTunnels(FlowsHelpers, TestCase):
    """
    vxoa-3077:Static route policies & tunnels using sub-interfaces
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
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)
    
    def sendFlows(self, interval):
        sendTrafficsOnPortsByTcpPerf(self.tgs[2], self.tgs[0], self.port)
        sendTrafficsOnPortsByTcpPerf(self.tgs[3], self.tgs[1], self.port)
        self.step.genInfo("Wait for %s seconds." % interval)
        time.sleep(interval)
    
    def abortFlows(self):
        abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[0])
        abortSendTrafficsByTcpPerf(self.tgs[3], self.tgs[1])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
    
    def test_StaticRoutePoliciesTunnels(self):
        self.test_tgs = [[[self.tgs[0], self.tgs[2]], [self.tgs[1], self.tgs[3]]],
                        [[self.tgs[2], self.tgs[0]], [self.tgs[3], self.tgs[1]]]]
        
        self.step.genStep("Create tunnels and create route policies using these tunnels: %s." % self.tnames)
        for i,spsession in enumerate(self.spsessions):
            for j in range(2):
                printCliError(spsession.execute("interface tunnel %s create %s %s 32 auto udp" % (self.tnames[i][j], self.test_tgs[i][j][0]['app_ip'], self.test_tgs[i][j][1]['app_ip'])))
                printCliError(spsession.execute("interface tunnel %s admin up" % self.tnames[i][j]))
                printCliError(spsession.execute("route-map map1 %s0 match protocol ip %s any-ipv4 app any dscp any vlan any" % (j+1, self.test_tgs[i][j][0]['app_ip']+'/32')))
                printCliError(spsession.execute("route-map map1 %s0 set tunnel %s if-down pass-through" % (j+1, self.tnames[i][j])))
        
        self.step.genStep('Send tcp flows from TG1 to TG3, TG2 to TG4.')
        self.step.genStep('Verify flows are optimized and using the correct tunnels.')
        self.expFlows = [[[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[0][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[0][1]]],
                     [[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[1][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[1][1]]]]
        assert_true(self.verifyFlows(0,2,ports=self.port))
        
    def tearDown(self):
        try:
            self.abortFlows()
            clearAllTgInfos(self.tgs)
            for spsession in self.spsessions:
                spsession.execute("system auto-tunnel disable")
                deleteRoutePolicies(spsession)
            deleteTunnel(self.spsessions)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass

        
