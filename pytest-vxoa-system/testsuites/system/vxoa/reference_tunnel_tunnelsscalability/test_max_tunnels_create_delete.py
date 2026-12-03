import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.cli.configurationcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router_max_tunnels,
    pytest.mark.reference_tunnel_tunnelsscalability,
    pytest.mark.TestMaxTunnelsCreateDelete,
    pytest.mark.skip()
]
class TestMaxTunnelsCreateDelete(FlowsHelpers, TestCase):
    """
    vxoa-3115:Verify max tunnels could be created/deleted and function well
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
        self.max_tun = min(self.max_num ** 2, self.max_tun)
        self.max_bw = int(self.scalars['maxWanBandwidth']) * 1024
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.cfg = ConfigurationCli()
        self.orig_cfgs = [self.cfg.getActiveConfigurationFile(x) for x in self.spsessions]
        self.cfg_bak = "orig_cfgs_bak"
        for s, c in zip(self.spsessions, self.orig_cfgs ):
             self.cfg.backupRunningCfg(s, c, self.cfg_bak)

        # port number should be odd
        self.ports = [x for x in range(60001, 60001 + self.max_tun * 2) if x % 2 == 1]
        # Workaround to avoid bug in session.py in tools
        for sess in self.spsessions:
            applianceCliToShell(sess)
            applianceShellToCli(sess)
        # Get original alarms
        self.orig_alarms = self.__getAlarms()
        self.step.genInfo("Original alarms: %s." % self.orig_alarms)
        # Clear all route policies on both ends
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        # Clear all tunnels first on both ends
        deleteTunnel(self.spsessions)
        # Record the original system resources and alarms
        self.recSysResources(self.spsessions)
        
    def test_MaxTunnelsCreateDelete(self):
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
        # Send flow with low bandwidth through all ports
        self.__sendFlows('low')
        # Verify flow through specific port is transferred via configured tunnel
        self.__verifyFlows()
        # Abort traffic
        abortSendTrafficsByTcpPerf(self.tga, self.tgb)
        time.sleep(15)
        # Send flow with high bandwidth through all ports
        self.__sendFlows('high')
        # Verify flow through specific port is transferred via configured tunnel
        self.__verifyFlows(all_tunnels='no')
        # Abort traffic
        abortSendTrafficsByTcpPerf(self.tga, self.tgb)
        time.sleep(15)
        # Send flow with combination bandwidth through all ports
        self.__sendFlows('combination')
        # Verify flow through specific port is transferred via configured tunnel
        self.__verifyFlows()
        # Abort traffic
        abortSendTrafficsByTcpPerf(self.tga, self.tgb)

    def tearDown(self):
        try:
            # Restore all settings
            abortSendTrafficsByTcpPerf(self.tga, self.tgb)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            self.step.genStep("Restore settings.")
            for s in self.spsessions:
                self.cfg.restoreConfigurationFile(s, self.cfg_bak)
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(15)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
    
    def __getAlarms(self):
        # Get current alarms
        alarms = []
        for sess in self.spsessions:
            alarms.append(sess.execute("show alarms"))
        return alarms
    
    def __sendFlows(self, mode):
        # Send traffic with different bandwidth
        # 1. low traffic through max tunnels 
        # 2. high traffic through one tunnel 
        # 3. low and high combination traffic through max tunnels
        assert_true(self.verifyFlowsCount(expected=0, loops=24, other_app='no'))
        assert_true(self.verifyFlowsCount(expected=0, loops=24, other_app='yes'))
        low_bw = int(0.01 * self.max_bw)
        high_bw = self.max_bw
        if mode == 'low':
            self.step.genStep("Start sending low traffic through maximum tunnels up.")
            sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, self.ports, low_bw)
        if mode == 'high':
            self.step.genStep("Start sending high traffic high through one tunnel.")
            sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, [self.ports[0]], high_bw)
        if mode == 'combination':
            self.step.genStep("Combine low and high traffic through maximum tunnels up.")
            sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, self.ports[:self.max_tun/2], high_bw)
            sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, self.ports[self.max_tun/2:], low_bw)
        self.recSysResources(self.spsessions)
    
    def __verifyFlows(self, all_tunnels='yes', loops=24, interval=10):
        # Verify flow through specific port is transferred via configured tunnel
        # Use rest data to verify
        self.step.genStep('Verify flow through specific port is transferred via the configured tunnel.')
        for i, other_app in enumerate(['no', 'yes']):
            enough_flows = False
            exp_flows = list(map(list, list(zip(self.ports, self.tunnels[i])))) if all_tunnels=='yes' else [[self.ports[0], self.tunnels[i][0]]]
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
