import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.subinterfaces,
    pytest.mark.TestAutoOptTunnels,
    pytest.mark.skip()
]
class TestAutoOptTunnels(FlowsHelpers, TestCase):
    """
    vxoa-3076:Auto opt, Auto Tunnels using sub-interfaces
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tnames = [['auto_tun_%s_to_%s' % (self.tgs[0]['app_ip'], self.tgs[2]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs[1]['app_ip'], self.tgs[3]['app_ip'])],
                       ['auto_tun_%s_to_%s' % (self.tgs[2]['app_ip'], self.tgs[0]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs[3]['app_ip'], self.tgs[1]['app_ip'])]]
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
    
    def sendFlows(self, interval):
        sendTrafficsOnPortsByTcpPerf(self.tgs[2], self.tgs[0], self.port)
        sendTrafficsOnPortsByTcpPerf(self.tgs[3], self.tgs[1], self.port)
        self.step.genInfo("Wait for %s seconds." % interval)
        time.sleep(interval)
    
    def abortFlows(self):
        abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[0])
        abortSendTrafficsByTcpPerf(self.tgs[3], self.tgs[1])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        
    def test_AutoOptTunnels(self):
        self.step.genStep("Configure appliances to use default route policy. Enable 'Automatically establish tunnels' and 'Use shared subnet information'.")
        for spsession in self.spsessions:
            deleteRoutePolicies(spsession)
            printCliError(spsession.execute("system auto-tunnel enable"))
            printCliError(spsession.execute("system auto-subnet enable"))
            
        self.step.genStep('Send tcp flows from TG1 to TG3, TG2 to TG4.')
        self.expFlows = [[[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[0][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[0][1]]],
                     [[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[1][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[1][1]]]]
        assert_true(self.verifyFlows(0,2,ports=self.port))
        
    def tearDown(self):
        try:
            self.abortFlows()
            clearAllTgInfos(self.tgs)
            deleteTunnel(self.spsessions)
            for spsession in self.spsessions:
                spsession.execute("system auto-tunnel disable")
                deleteRoutePolicies(spsession)
                spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass

        
