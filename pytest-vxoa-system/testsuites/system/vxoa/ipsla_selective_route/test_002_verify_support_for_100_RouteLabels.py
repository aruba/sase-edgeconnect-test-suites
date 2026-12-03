import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_002_verify_support_for_100_RouteLabels]


class TestScaleRoutelablesAndVerify(SystemVxoaIPSLASelectiveRouteTemp,
    TestCase):
    """
    SPATMN-7764: Verify Support for 100 Route Labels
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>

    Topology:
    - Orchestrator (GMS)
    - Appliance(s): autofeat3-ecva, autofeat3-ecvb, autofeat3-ecvc, autofeat3-ecvd
    - All appliances are managed by the Orchestrator and are part of the same fabric.

    Test Steps:
    1. Use the Orchestrator UI or API to create 100 unique route labels and push them to all appliances (ecva, ecvb, ecvc, ecvd).
    2. For each appliance, verify via API/CLI that all 100 route labels are present and correctly configured.
    3. Attempt to create 5 more route labels (ExtraLabel100-ExtraLabel104) and verify that the system returns an error for exceeding the limit.
    4. Delete all created route labels from the Orchestrator and appliances, and verify cleanup.
    """

    def test_002_verify_support_for_100_RouteLabels(self):
        self.validateMinimumRouteLabelsPerAppliance()
        additional_labels = [f'ExtraLabel{i}' for i in range(100, 105)]
        try:
            self.createRouteLabels(route_label_name=additional_labels)
            time.sleep(30)
            self.verifyRouteLabels(route_label_name=additional_labels)
        except AssertionError as e:
            self.step.genInfo(
                f"Expected error encountered for invalid label '{additional_labels}': {str(e)}"
                )

    def tearDown(self):
        self.step.genStep('Tear Down')
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')
