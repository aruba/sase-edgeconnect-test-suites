import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router_max_tunnels,
    pytest.mark.reference_tunnel_tunnelsscalability,
    pytest.mark.TestMaxTunnelsDownUp,
    pytest.mark.skip()
]
class TestMaxTunnelsDownUp(FlowsHelpers, TestCase):
    """
    vxoa-3116:Verify up to 100 alarms will be generated/cleared for tunnels down/up operations
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.apps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.apps]
        self.scalars = applianceGet(RestURL.SCALARS)
        self.max_num = int(self.scalars['maxSubInterfaces'])
        self.max_tun = int(self.scalars['maxTunnels'])
        # compare max_num**2 with max_tun to genIpPairs for createTunnels to avoid NoneType error of int_pairs
        self.max_tun = min(self.max_num ** 2, self.max_tun)
        # Clear all route policies on both ends
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        # Clear all tunnels first on both ends
        deleteTunnel(self.spsessions)
        # Record the original system resources and alarms
        self.recSysResources(self.spsessions)
        self.sys_mode = getSystemMode(self.spsessions[0])
        
    def test_MaxTunnelsDownUp(self):
        # Create maximum interfaces on both ends
        self.interfaces = self.createSubInterfaces(self.spsessions, self.max_num, self.sys_mode)
        # Create maximum tunnels on both ends
        # Ensure each interface is covered by tunnel(s)
        self.tunnels = self.createTunnels(self.spsessions, self.interfaces)
        # Ensure maximum tunnels are created, their status are up - active
        self.verifyTunnelsUpCount(self.spsessions, self.max_tun)
        # Admin down all tunnels
        self.__configAdmin("down")
        # Verify alarm for each tunnel down issue is generated
        self.__verifyAlarms(True)
        # Admin up all tunnels
        self.__configAdmin("up")
        # Verify alarms are all cleared
        self.__verifyAlarms(False)
        
    def tearDown(self):
        try:
            # Restore all settings
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.apps)
            self.deleteSubInterfaces(self.spsessions, self.sys_mode)
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(15)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def __configAdmin(self, state):
        # Admin down/up tunnels
        self.step.genStep("Admin %s all tunnels." % state)
        for tunnel in self.tunnels[0]:
            printCliError(self.spsessions[0].execute("interface tunnel %s admin %s" % (tunnel, state)))
        time.sleep(15)
        self.recSysResources(self.spsessions)
    
    def __verifyAlarms(self, generated):
        # Verify tunnel down alarms are generated or not
        self.step.genStep("Verify tunnel down alarms are generated: %s." % generated)
        alarms = self.spsessions[1].execute("show alarms outstanding")
        for tunnel in self.tunnels[1]:
            msg = "%s Tunnel state is Down" % tunnel
            assert_equal(msg in alarms, generated, "Current alarms: %s." % alarms)
            
            
