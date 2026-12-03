import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_016_verify_route_label_config_post_reload]


class TestVerifyRoutelableConfigPostReload(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7789: Verify Route Label Configuration Post Appliance Reload
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels using API and verify their configuration on the appliance.
    2. Configure IPSLA to monitor a Route Label associated with an interface using API and verify IPSLA functionality.
    3. Simulate interface down and verify IPSLA and Route Label alarm state.
    4. Reload (reboot) the appliance and verify via CLI/API that the Route Label configuration and IPSLA monitoring persist and function correctly after reload.
    5. Clean up by restoring interface state and deleting Route Labels.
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

    def test_016_verify_route_label_config_post_reload(self):
        self.route_labels = ['RLabel0', 'RLabel-1', 'RLabel_2', 'rlabel-1',
            'RLABEL_2']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True,
                                 delete_ipsla=True,route_label_name=self.route_labels[0],rebootapp=True)

    def tearDown(self):
        self.step.genStep('Tear Down')
        try:
            ipsladata = {}
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
            self.upInterfaceForPing()
            self.deleteRouteLabels()
            self.step.genInfo('Test Completed Successfully')
        except:
            self.step.genWarning('Tear Down Failed')
            raise