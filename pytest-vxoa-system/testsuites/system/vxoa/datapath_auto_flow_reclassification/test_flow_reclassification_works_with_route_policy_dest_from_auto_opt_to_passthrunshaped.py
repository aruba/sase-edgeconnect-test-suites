import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_dest_from_auto_opt_to_passthrunshaped
]
class TestFlowReclassificationWorksWithRoutePolicyFromAutoOptToPassthrunshaped(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27944 : Change Destination from auto optimize to pass through unshaped, verify flow gets re-classified in 60 sec
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.destination1 = self.drive_data['destination'][3]
        self.destination2 = self.drive_data['destination'][1]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel1 = getTunnelInfo(self.spsessions[0])['name']
        self.tunnel2 = self.drive_data['tunnel'][1]
        self.protocol = self.drive_data['protocol'][1]
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel1))

    def test_FlowReclassificationWorksWithRoutePolicyFromAutoOptToPassthrunshaped(self):
        """
        Preconditions:
        1. Enable subnet sharing
        2. There are tunnels active between SPA and SPB.(e.g.gms_SEL4-VX1000A_SEL4-VX1000B)
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the destination to 'auto optimize'.
        3. Generate Traffic :Non TCP accelerated Flows(e.g. UDP)
        4. Check the original tunnel is 'gms_SEL4-VX1000A_SEL4-VX1000B'.
        5. Update the route policy,set the destination to 'pass through unshaped'.
        6. Verify the tunnel after Flows Reclassification is 'pass-through-unshaped' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()
