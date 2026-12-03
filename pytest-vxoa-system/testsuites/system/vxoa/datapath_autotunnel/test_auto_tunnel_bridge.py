import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_autotunnel,
    pytest.mark.test_auto_tunnel_bridge,
    pytest.mark.skip()
]
class TestAutoTunnelBridge(FlowsHelpers, TestCase):
    """
    vxoa-2932:Verify auto tunnel in bridge mode.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        params = GmsTestGlobals.getTestbed().testbed['parameters']
        self.tuns= ["auto_tun_%s_to_%s" % (params['SP1_APPIP'].strip(), params['SP2_APPIP'].strip()), "auto_tun_%s_to_%s" % (params['SP2_APPIP'].strip(), params['SP1_APPIP'].strip())]
        
    def test_AutoTunnelBridge(self):
        self.step.genStep('Delete existing tunnels and enable option "Automatically establish tunnels".')
        deleteTunnel(self.spsessions)
        for session in self.spsessions:
            printCliError(session.execute("system auto-tunnel enable"))
        
        self.step.genStep('Generate a flow.')
        time.sleep(10)
        pinging(self.tgs[0], self.tgs[1])
        self.step.genStep('Wait for 30 seconds.')
        time.sleep(30)
        
        self.step.genStep('Verify tunnels are established automatically.')
        for i,other_app in enumerate(['no', 'yes']):
            assert_true(self.verifyTunnelUp(self.tuns[i], other_app=other_app))
        
        self.step.genStep('Navigate to Monitoring -> Flows, verify flow is transferred via the auto tunnel.')
        if compareApplianceVersion(self.spsessions[0],'8.1.9'):
            for i, other_app in enumerate(['no', 'yes']):
                assert_true(self.verifyFlowsCount(expected=3, other_app=other_app, ports=['0']))
                actual_list=selColumns(self.flows,[3])
                local_k = 0
                local_a = 0
                while local_k< len(actual_list):
                    if 'auto_tun' in actual_list[local_k][0]:
                        local_a =local_k
                    local_k=local_k+1
                assert_equal([actual_list[local_a]], [[self.tuns[i]]])
        else:
            for i, other_app in enumerate(['no', 'yes']):
                assert_true(self.verifyFlowsCount(expected=1, other_app=other_app, ports=['0']))
                assert_equal(selColumns(self.flows, [3]), [[self.tuns[i]]])

        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)
            resetTunnel(self.spsessions, self.sps)
            time.sleep(30)
            for sess in self.spsessions:
                sess.execute("system auto-tunnel disable")
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
