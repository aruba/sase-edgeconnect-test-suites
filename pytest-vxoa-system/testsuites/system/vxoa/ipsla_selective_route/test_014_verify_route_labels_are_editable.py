import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_014_verify_route_labels_are_editable
              ]


class TestRoutelabelsAreEditable(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7776: Verify Route Labels are Editable
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels using API and verify their configuration on the appliance.
    2. Configure IPSLA to monitor a Route Label using API and verify IPSLA functionality.
    3. Edit (rename) an existing Route Label using API and verify that the change is reflected in the appliance configuration with the same label ID.
    4. Verify IPSLA functionality and configuration with the updated Route Label name.
    5. Clean up by removing Route Labels and restoring configuration.
    """
    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'http-monitor'
        self.ipsla_interface = "wan2"
        self.metric_comb = "metric-or"
        self.ipsla_source = "tunnel"
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "20"]
        self.rtt_thresh = ["10", "20"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]
        self.expected_alarm = 1


    def test_014_verify_route_labels_are_editable(self):
        self.route_labels = ["Hub-Label", "Spoke-Label", "test-Label"]
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True,
                                 delete_ipsla=True, route_label_name=self.route_labels[0])
        new_label_name = "Hub-Label_New"
        self.updateRouteLabel(route_label_name=self.route_labels[0], new_label_name=new_label_name)
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True,
                                 delete_ipsla=True, route_label_name=new_label_name)



    def tearDown(self):
        self.step.genStep('Tear Down')
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')
