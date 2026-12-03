import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.backwardcompatibility,
    pytest.mark.TestBackwardCompatibilityAutoTunnel,
    pytest.mark.skip()
]
class TestBackwardCompatibilityAutoTunnel(FlowsHelpers, TestCase):
    """
    vxoa-3062:Auto-Tunnel between two different compatible releases.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.tnames = [['auto_tun_%s_to_%s' % (self.tgs[0]['app_ip'], self.tgs[2]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs[1]['app_ip'], self.tgs[2]['app_ip'])],
                       ['auto_tun_%s_to_%s' % (self.tgs[2]['app_ip'], self.tgs[0]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs[2]['app_ip'], self.tgs[1]['app_ip'])]]
        info = getPartitions(self.spsessions[0]) # Get initial version for SP1
        self.init_ver = info[info['last']]
        self.skip_errors = True
        
    def sendFlows(self, interval=5):
        # Send flows from TG1, TG2 to TG3
        sendTrafficsOnPortsByTcpPerf(self.tgs[2], self.tgs[0], self.port, optimized=0, number=1, duration=1200)
        sendTrafficsOnPortsByTcpPerf(self.tgs[2], self.tgs[1], self.port, optimized=0, number=1, duration=1200)
        self.step.genInfo("Wait for %s seconds." % interval)
        time.sleep(interval)
    
    def abortFlows(self):
        # Abort flows
        abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[0])
        abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[1])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
    
    def test_BackwardCompatibilityAutoTunnel(self):
        self.step.genStep("Install SP1 with release 7.3 and SP2 with release 8.x(since the init version for SP2 is 8.x, so no need to upgrade on it).")

        # 7.3 is too old to support, change to 8.0
        # self.upgradeImage('<redacted-ip>_62228', 'http://mi3/builds/releases/<redacted-ip>_62228/image-<redacted-ip>_62228.zip')
        self.upgradeImage((lab_credentials.get('ip_0284') + '_63501'), ('http://mi3/builds/releases/' + lab_credentials.get('ip_0284') + '_63501/image-' + lab_credentials.get('ip_0284') + '_63501.zip'))

        self.step.genStep("Only default route policy configured in both SP1 & SP2 appliances.")
        for spsession in self.spsessions:
            deleteRoutePolicies(spsession)
        
        self.step.genStep('Ensure "automatically establish tunnels" and "use shared subnet information" are enabled.')
        for spsession in self.spsessions:
            printCliError(spsession.execute("system auto-tunnel enable"))
            printCliError(spsession.execute("system auto-subnet enable"))
        
        self.step.genStep("Send flows from TG1, TG2 to TG3. Verify tunnels auto_tun_SP1_bvi0_ip_to_SP2_bvi0_ip, auto_tun_sp1_biv1_ip_to_sp2_bvi0_ip are generated. And flows are transmitted in them.")
        self.expFlows = [[[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[0][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[0][1]]], 
                    [[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[1][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[1][1]]]]
        assert_true(self.verifyFlows(0,2,ports=self.port))
        
    def tearDown(self):
        try:
            self.abortFlows()
            clearAllTgInfos(self.tgs)
            deleteTunnel(self.spsessions)
            for spsession in self.spsessions:
                spsession.execute("system auto-tunnel disable")
                spsession.execute("write memory")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.upgradeImage(self.init_ver)
            list(map(lambda x: x.close(), self.spsessions))
