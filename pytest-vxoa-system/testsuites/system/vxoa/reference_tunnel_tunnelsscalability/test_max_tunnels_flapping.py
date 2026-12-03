import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router_max_tunnels,
    pytest.mark.reference_tunnel_tunnelsscalability,
    pytest.mark.TestMaxTunnelsFlapping,
    pytest.mark.skip()
]
class TestMaxTunnelsFlapping(FlowsHelpers, TestCase):
    """
    vxoa-3117:Verify flow will be redirected to next tunnel configured in Route Policy after flapping tunnel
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
        # Clear all route policies on both ends
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        # Clear all tunnels first on both ends
        deleteTunnel(self.spsessions)
        self.sys_mode = getSystemMode(self.spsessions[0])
        
    def test_MaxTunnelsFlapping(self):
        # Create maximum interfaces on both ends
        self.interfaces = self.createSubInterfaces(self.spsessions, self.max_num, self.sys_mode)
        # Create maximum tunnels on both ends
        # Ensure each interface is covered by tunnel(s)
        self.tunnels = self.createTunnels(self.spsessions, self.interfaces)
        # Ensure maximum tunnels are created, their status are up - active
        self.verifyTunnelsUpCount(self.spsessions, self.max_tun)
        # Create a route policy entry for a specific port matching with an individual tunnel
        self.__createRoutePolicies()
        # Verify maximum route policies are created and match with tunnels
        self.verifyRoutePoliciesCount(self.spsessions, self.max_tun)
        
        self.step.genStep("Send icmp flow from tga to tgb.")
        assert_true(self.verifyFlowsCount(expected=0, loops=24, other_app='no'))
        assert_true(self.verifyFlowsCount(expected=0, loops=24, other_app='yes'))
        pinging(self.tga, self.tgb)
        time.sleep(3)
        
        for i,tunnel in enumerate(self.tunnels[0]):
            self.step.genStep("Admin down tunnel %s and verify flow is redirected to next tunnel." % tunnel)
            self.spsessions[0].execute("interface tunnel %s admin down" % tunnel)
            time.sleep(3)
            rest_data = applianceGet(RestURL.FLOWS)['flows'][0]
            act_entry = [rest_data[3], rest_data[27]]
            next_index = i + 1
            if next_index == len(self.tunnels[0]):
                exp_entry = ['icmp', 'pass-through']
            else:
                exp_entry = ['icmp', self.tunnels[0][next_index]]
            self.step.genInfo("Act entry: %s, exp entry: %s." % (act_entry, exp_entry))
            assert_equal(act_entry, exp_entry)

    def tearDown(self):
        try:
            # Restore all settings
            pingAbort(self.tga)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.apps)
            self.deleteSubInterfaces(self.spsessions, self.sys_mode)
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(15)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
    
    def __createRoutePolicies(self):
        # Create a route policy entry for specific port matching with an individual tunnel
        # e.g. route-map map1 1 match protocol icmp any any
        # e.g. route-map map1 1 set tunnel gms_SEL4-VX1000A_SEL4-VX1000B if-down continue
        self.step.genStep("Create a route map entry for each tunnel on spa using CLI. (map each port to each tunnel)")
        prios = list(range(1, self.max_tun+1))
        for i, sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            for j in range(len(self.tunnels[i])):
                printCliError(sess.execute("route-map map1 %s match protocol icmp any any" % prios[j]))
                printCliError(sess.execute("route-map map1 %s set tunnel %s if-down continue" % (prios[j], self.tunnels[i][j])))
