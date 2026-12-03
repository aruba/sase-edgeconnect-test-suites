import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_021_verify_route_label_uptime_of_each_label
              ]


class TestVerifyRouteLabelUptimeOfEachLabel(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7794: Verify Route Label Uptime of Each Label
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels using API and verify their configuration on the appliance.
    2. Update the IPSLA condition for a Route Label and add a static route associated with that label.
    3. Configure and verify multiple IPSLA managers to monitor the created Route Labels.
    4. Verify the state and uptime of each Route Label, including alarm state and transitions when the monitored interface state changes.
    5. Clean up by restoring interface state, removing static routes, and deleting Route Labels.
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
        self.reach_thresh2 = ["3", "20"]
        self.loss_thresh2 = ["10", "20"]
        self.rtt_thresh2 = ["10", "20"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]
        self.multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Up", "MGR_ip-monitor_2" : "Down", "MGR_http-monitor_2": "Down", "MGR_ip-monitor_3" : "Down", "MGR_ip-monitor_4" : "Down"}
        self.changed_multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Up", "MGR_ip-monitor_2" : "Up", "MGR_http-monitor_2": "Up", "MGR_ip-monitor_3" : "Up", "MGR_ip-monitor_4" : "Up"}
        self.multiple_ipsla_combination = "inthttp"
        self.ipsla_manager_list = ["MGR_http-monitor_2", "MGR_port-monitor_2"]
        self.expected_alarm = 2
        self.static_route = (lab_credentials.get('ip_1367') + "/24")


    def test_021_verify_route_label_uptime_of_each_label(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.updateRouteLabel(route_label_name=self.route_labels[0], ipsla_condition="True")
        self.addStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route, routeLabel=self.route_labels[0])
        self.systemVxoaIPSLATemp(conf_ipsla=False, conf_multiple_ipsla=True, check_ipsla_state=True,
                                 change_int_state=True, check_action=True,  delete_ipsla=True, route_check=True, route_label_name=self.route_labels[0],route_label_alarm=True)

    def tearDown(self):
        self.step.genStep('Tear Down')
        self.upInterfaceForPort()
        self.upInterfaceForPing()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteStaticRouteOnSP(sp=self.sp, prefix=self.static_route, routeLabel=self.route_labels[0])
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')
