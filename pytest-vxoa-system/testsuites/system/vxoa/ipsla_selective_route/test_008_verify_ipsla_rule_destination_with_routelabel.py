import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_008_verify_ipsla_rule_destination_with_routelabel
              ]


class TestVerifyIPSLARuleDestinationWithRoutelabel(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7770: Verify IPSLA Rule Destination with Route Label
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>

    Topology:
    - Orchestrator (GMS)
    - Device Under Test (DUT): autofeat3-ecvc
    - Traffic Generator (TG): autofeat3-tge
    - WAN Emulator: WANem
    - VTI tunnel established between ecvc and tge over vr1 via WANem
    - Other appliances (ecva, ecvb, ecvd) are present but not directly involved in this test
    - The overlay and IPSLA rule destination are configured using the created route label

    Topology Diagram (skeleton):

        [Orchestrator]
              |
           [ecvc] (DUT)
               |
           [WANem]
              |
           (vr1/VTI tunnel)
              |
           [tge: TG]

    Test Steps:
    1. Use the Orchestrator API to create multiple route labels and push them to all appliances (ecva, ecvb, ecvc, ecvd).
    2. On the DUT (ecvc), verify via API/CLI that all route labels are present and correctly configured.
    3. Create an overlay network on ecvc with a route label (e.g., 'IPSLA_Overlay') and configure an IPSLA rule destination using that label.
    4. Verify that the IPSLA state for the overlay is Up and functioning as expected (traffic is monitored and state is correct).
    5. Clean up by removing overlays and route labels from ecvc and Orchestrator, and restoring configuration.
    """

    def test_008_verify_ipsla_rule_destination_with_routelabel(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.createOverlayNetworkWithRoutelabel(overlay_name="test_ipsla_rule",route_label_name=self.route_labels[0])
        self.configIPSLARuleDestination(route_label_name=self.route_labels[0])
        time.sleep(60)
        self.verifyIPSLAStateOfOverlay(routeLabel=self.route_labels[0],exp_state="Up",sp=self.sp)


    def tearDown(self):
        self.step.genStep('Tear Down')
        self.cleanup_overlays()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')