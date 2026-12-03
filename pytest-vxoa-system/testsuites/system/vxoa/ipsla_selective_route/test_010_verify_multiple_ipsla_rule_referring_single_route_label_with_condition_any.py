import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_010_verify_multiple_ipsla_rule_referring_single_route_label_with_condition_any
              ]


class TestVerifyMultipleIPSLARuleReferringSingleRoutelabelWithConditionAny(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7772: Verify Multiple IPSLA Rules Referring Single Route Label with Condition 'Any'
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>

    Test Steps:
    1. Use the Orchestrator API to create multiple route labels and push them to all appliances (ecva, ecvb, ecvc, ecvd).
    2. On the DUT (ecvc), verify via API/CLI that all route labels are present and correctly configured.
    3. Configure multiple IPSLA rules (of different types: http, port, ip) on ecvc, all referring to a single route label and set the condition to 'any'.
    4. Verify that the route label alarm and route state behave as expected when any referenced IPSLA rule is up (route label state is Up if any IPSLA rule is Up).
    5. Simulate interface or path state changes (e.g., bring down interfaces or make monitored URLs unreachable) and verify alarm and route state transitions (route label state transitions to Down only if all IPSLA rules are Down).
    6. Restore all interfaces/paths and verify that the route label and IPSLA state return to Up.
    7. Clean up by restoring interface state and deleting route labels and IPSLA rules from ecvc and Orchestrator.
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
        self.static_route = "0.0.0.0/0"
        self.ipsla_condition = "any"


    def test_010_verify_multiple_ipsla_rule_referring_single_route_label_with_condition_any(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.updateRouteLabel(route_label_name=self.route_labels[0], ipsla_condition="True")
        self.systemVxoaIPSLATemp(conf_ipsla=False, conf_multiple_ipsla=True, check_ipsla_state=True,
                                 change_int_state=True, check_action=True,  delete_ipsla=True, route_label_name=self.route_labels[0],route_label_alarm=True)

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
