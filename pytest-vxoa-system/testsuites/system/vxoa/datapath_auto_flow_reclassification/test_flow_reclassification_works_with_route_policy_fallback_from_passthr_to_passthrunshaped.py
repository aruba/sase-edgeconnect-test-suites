import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_fallback_from_passthr_to_passthrunshaped
]
class TestFlowReclassificationWorksWithRoutePolicyFallbackFromPassthrToPassthrunshaped(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28011: Change fallback from pass through to pass through unshaped, verify flow gets re-classified in 60 second
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.destination1 = self.drive_data['destination'][3]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel = getTunnelInfo(self.spsessions[0])['name']
        self.tunnel1 = self.drive_data['tunnel'][0]
        self.tunnel2 = self.drive_data['tunnel'][1]
        self.spsessions[0].execute("interface tunnel %s admin down" % self.tunnel)
        self.fallback2=self.drive_data['fallback'][1]
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][1]

    def updateRoutePolicies(self):
        self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down %s" % (self.priority1,self.fallback2))

    def test_FlowReclassificationWorksWithRoutePolicyFallbackFromPassthrToPassthrunshaped(self):
        """
        Preconditions:
        1. Enable subnet sharing
        2. There are tunnels between SPA and SPB(e.g.gms_SEL4-VX1000A_SEL4-VX1000B) and the status are down.
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the destination to 'auto optimize',the Fallback to 'pass-through'.
        3. Generate Traffic :UDP
        4. Check the original tunnel is 'pass-through'.
        5. Update the route policy,set the Fallback to 'pass-through-unshaped'.
        6. Verify the tunnel after Flows Reclassification is 'pass-through-unshaped' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.step.genStep("Reset tunnels.")
        resetTunnel(self.spsessions, self.sps)
