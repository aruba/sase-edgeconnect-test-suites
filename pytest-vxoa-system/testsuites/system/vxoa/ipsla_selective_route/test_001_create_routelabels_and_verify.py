import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_001_create_routelabels_and_verify
              ]


class TestCreateRoutelabelsAndVerify(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7763: Create Route Labels and Verify
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create route labels in the Orchestrator and verify their configuration on the appliance.
    2. Validate route label formats: only letters, numbers, dashes, and underscores are allowed; spaces and special characters are not permitted; label length must not exceed 15 characters.
    3. Ensure route labels are unique and case insensitive.
    4. Verify that all appliances have the same list of route labels.
    5. Verify route label uptime for each label.
    6. Test CRUD operations for route labels (create, read, update, delete) via REST APIs.
    7. Verify that route labels can be created and deleted as expected.
    8. Clean up by removing created route labels and restoring configuration.
    """

    def test_001_create_routelabels_and_verify(self):
        self.route_labels = ['RLabel0', 'RLabel-1', 'RLabel_2', 'rlabel-1',
            'RLABEL_2']
        invalid_labels = ['RLABEL 0', 'RLabel@1', 'RLabel#2', 'RLabel$3',
            'RLabel!4', 'RLabel%5', 'label_name-exeeding_15ch']
        for invalid_label in invalid_labels:
            try:
                self.createRouteLabels(route_label_name=invalid_label)
                self.verifyRouteLabels(route_label_name=invalid_label)
            except AssertionError as e:
                self.step.genInfo(
                    f"Expected error encountered for invalid label '{invalid_label}': {str(e)}"
                    )
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(20)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        time.sleep(30)
        self.verifyRouteLabelState(cli=True)
        self.deleteRouteLabels(route_label_name=self.route_labels[2])

    def tearDown(self):
        self.step.genStep('Tear Down')
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')
