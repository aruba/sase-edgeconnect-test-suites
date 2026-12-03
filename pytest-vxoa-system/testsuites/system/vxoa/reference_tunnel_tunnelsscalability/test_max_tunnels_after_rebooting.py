import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router_max_tunnels,
    pytest.mark.reference_tunnel_tunnelsscalability,
    pytest.mark.TestMaxTunnelsAfterRebooting,
    pytest.mark.skip()
]
class TestMaxTunnelsAfterRebooting(FlowsHelpers, TestCase):
    """
    vxoa-3119:Verify tunnels function well after rebooting
    tgb with 4G memory will be out of memory during running the case.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.apps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.apps]
        self.tgs_info = createAllTgInfos()
        self.tga = self.tgs_info[0]
        self.tgb = self.tgs_info[1]
        self.scalars = applianceGet(RestURL.SCALARS)
        self.max_num = int(self.scalars['maxSubInterfaces'])
        self.max_tun = int(self.scalars['maxTunnels'])
        # compare max_num**2 with max_tun to genIpPairs for createTunnels to avoid NoneType error of int_pairs
        self.max_tun = min(self.max_num**2,self.max_tun)
        self.max_bw = int(self.scalars['maxWanBandwidth']) * 1024
        # port number should be odd
        self.ports = [x for x in range(60001, 60001 + self.max_tun * 2) if x % 2 == 1]
        # Clear all route policies on both ends
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        # Clear all tunnels first on both ends
        deleteTunnel(self.spsessions)
        # Record the original system resources and alarms
        self.recSysResources(self.spsessions)
        self.sys_mode = getSystemMode(self.spsessions[0])
        
    def test_MaxTunnelsAfterRebooting(self):
        # Create maximum interfaces on both ends
        self.interfaces = self.createSubInterfaces(self.spsessions, self.max_num, self.sys_mode)
        # Create maximum tunnels on both ends
        # Ensure each interface is covered by tunnel(s)
        self.tunnels = self.createTunnels(self.spsessions, self.interfaces)
        # Ensure maximum tunnels are created, their status are up - active
        self.verifyTunnelsUpCount(self.spsessions, self.max_tun)
        # Create a route policy entry for a specific port matching with an individual tunnel
        self.createRoutePolicies(self.spsessions, self.max_tun, self.tunnels, self.ports)
        # Verify maximum route policies are created and match with tunnels
        self.verifyRoutePoliciesCount(self.spsessions, self.max_tun)
        # Reboot appliances
        self.__rebootApps()
        # Ensure maximum tunnels are resumed, their status are up - active
        self.verifyTunnelsUpCount(self.spsessions, self.max_tun)
        # Send flow to verify tunnels function well
        self.__sendFlows()
        # Verify flows are transferred via the correct tunnels
        self.__verifyFlows()

    def tearDown(self):
        try:
            # Restore all settings
            abortSendTrafficsByTcpPerf(self.tga, self.tgb)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.apps)
            self.deleteSubInterfaces(self.spsessions, self.sys_mode)
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(15)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
    
    def __rebootApps(self):
        # Reboot appliances
        self.step.genStep("Reboot both appliances.")
        for i,sess in enumerate(self.spsessions):
            sess.execute("write memory")
            try:
                sess.execute("reboot")
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
        self.step.genStep("Wait for appliances up.")
        session.waitForAppliancesToReboot(self.spsessions)
        self.step.genStep("Wait for few seconds.")
        time.sleep(45)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.apps]
        self.recSysResources(self.spsessions)
    
    def __sendFlows(self):
        # Send traffic
        assert_true(self.verifyFlowsCount(expected=0, loops=24, other_app='no'))
        assert_true(self.verifyFlowsCount(expected=0, loops=24, other_app='yes'))
        self.step.genStep("Send traffic through all ports.")
        sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, self.ports)
        self.recSysResources(self.spsessions)
    
    def __verifyFlows(self, loops=24, interval=10):
        # Verify flow through specific port is transferred via configured tunnel
        # Use rest data to verify
        self.step.genStep('Verify flow through specific port is transferred via the configured tunnel.')
        for i, other_app in enumerate(['no', 'yes']):
            enough_flows = False
            exp_flows = list(map(list, list(zip(self.ports, self.tunnels[i]))))
            for i in range(loops):
                flows = applianceGet(RestURL.FLOWS, other_app)['flows']
                self.step.genInfo("%s flows are generated." % len(flows))
                if len(exp_flows) == len(flows):
                    enough_flows = True
                    break
                time.sleep(interval)
            assert_true(enough_flows, "Expected number of flows are not generated.")
            act_flows = []
            for flow in flows:
                # [Port2, Outbound Tunnel]
                act_flows.append([flow[17], flow[27]])
            assert_true(assertRecordsEqual(act_flows, exp_flows), "Exp flows: %s, act flows: %s." % (exp_flows, act_flows))
