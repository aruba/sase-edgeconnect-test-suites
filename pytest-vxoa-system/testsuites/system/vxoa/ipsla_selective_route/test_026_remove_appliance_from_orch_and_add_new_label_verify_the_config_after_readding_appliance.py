import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_026_remove_appliance_from_orch_and_add_new_label_verify_the_config_after_readding_appliance
              ]


class TestRemoveApplianceFromOrchAddNewLabelAndReaddAppliance(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7797: Route Label Orchestrator Sync and IPSLA Verification
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels in the Orchestrator and verify their configuration.
    2. Verify the state and configuration of Route Labels and update the IPSLA condition for a label.
    3. Validate IPSLA functionality with the created Route Labels.
    4. Remove an appliance from the Orchestrator.
    5. Create new Route Labels after appliance removal and verify their configuration.
    6. Re-add the appliance to the Orchestrator and verify that all Route Labels (old and new) are synchronized to the appliance.
    7. Update the IPSLA condition for a newly created label and validate IPSLA functionality again.
    8. Remove the appliance from the Orchestrator a second time.
    9. Delete one of the existing Route Labels in the Orchestrator.
    10. Re-add the appliance and verify that the deleted label is not present, and the appliance receives the updated Route Labels configuration from the Orchestrator.
    """


    def test_026_remove_appliance_from_orch_and_add_new_label_verify_the_config_after_readding_appliance(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.updateRouteLabel(route_label_name=self.route_labels[0], ipsla_condition="True")
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True,
                                 delete_ipsla=True, route_label_name=self.route_labels[0])
        self.step.genStep('Remove Appliance from Orchestrator')
        self.removeApplianceFromOrch(sp=self.sps[2])
        self.new_route_label = ['New-Label1', 'New-Label2']
        self.step.genStep('Create New Route Labels after removing appliance from Orchestrator')
        self.createRouteLabels(route_label_name=self.new_route_label)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.new_route_label)
        self.step.genStep('Re-add the Appliance to Orchestrator')
        self.reAddApplianceToOrch(sp=self.sps[2])
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels + self.new_route_label)
        self.verifyRouteLabelState()
        self.step.genStep('Verify the configuration after re-adding the appliance to Orchestrator')
        self.updateRouteLabel(route_label_name=self.new_route_label[0], ipsla_condition="True")
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True,
                             delete_ipsla=True, route_label_name=self.new_route_label[0])
        self.step.genStep('Remove Appliance from Orchestrator again')
        self.removeApplianceFromOrch(sp=self.sps[2])
        self.step.genStep('Delete one of the existing route labels')
        self.deleteRouteLabels(self.route_labels[0])
        self.reAddApplianceToOrch(sp=self.sps[2])
        self.step.genStep('Verify that once the appliance is reachable to the Orchestrator again, it receives the updated RouteLabels information')
        self.verifyRouteLabels(route_label_name=self.route_labels[1::] + self.new_route_label)


    def tearDown(self):
        self.step.genStep('Tear Down')
        self.upInterfaceForPort()
        self.reAddApplianceToOrch(sp=self.sps[2])
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteRouteLabels()
        self.DeleteallBGP()
        self.DeleteVTI()
        self.DeleteThirdpartyTunnel()
        self.step.genInfo('Test Completed Successfully')
