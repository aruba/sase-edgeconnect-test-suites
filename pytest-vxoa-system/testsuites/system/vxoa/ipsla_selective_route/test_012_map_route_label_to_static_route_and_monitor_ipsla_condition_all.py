import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_012_map_route_label_to_static_route_and_monitor_ipsla_condition_all
              ]


class TestMapRoutelabelToStaticRouteAndMonitorIpslaConditionAll(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7774: Map Route Label to Static Route and Monitor IPSLA with Condition 'All'
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>

    Test Steps:
    1. Use the Orchestrator API to create multiple route labels and push them to all appliances (ecva, ecvb, ecvc, ecvd).
    2. On the DUT (ecvc), verify via API/CLI that all route labels are present and correctly configured.
    3. Add a static route on ecvc and associate it with a route label (e.g., 'Hub-Label').
    4. Configure multiple IPSLA managers (of different types: http, port, ip) to monitor the created route label and associated static route, and set the IPSLA condition to 'all'.
    5. Verify that the route label alarm and route state behave as expected when all monitored static routes are up (route label state is Up only if all IPSLA rules are Up).
    6. Simulate interface or path state changes (e.g., bring down interfaces or make monitored URLs unreachable) and verify alarm and route state transitions (route label state transitions to Down if any IPSLA rule is Down).
    7. Restore all interfaces/paths and verify that the route label and IPSLA state return to Up.
    8. Clean up by restoring interface state, removing static routes, and deleting route labels from ecvc and Orchestrator.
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
        self.multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Down", "MGR_ip-monitor_2" : "Down", "MGR_http-monitor_2": "Down", "MGR_ip-monitor_3" : "Down", "MGR_ip-monitor_4" : "Down"}
        self.changed_multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Up", "MGR_ip-monitor_2" : "Up", "MGR_http-monitor_2": "Up", "MGR_ip-monitor_3" : "Up", "MGR_ip-monitor_4" : "Up"}
        self.multiple_ipsla_combination = "inthttp"
        self.ipsla_manager_list = ["MGR_http-monitor_2", "MGR_port-monitor_2"]
        self.static_route = (lab_credentials.get('ip_1367') + "/24")
        self.expected_alarm = 3
        self.ipsla_condition="all"


    def test_012_map_route_label_to_static_route_and_monitor_ipsla_condition_all(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.addStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route, routeLabel=self.route_labels[1])
        #self.updateRouteLabel(route_label_name=self.route_labels[0], ipsla_condition="True")
        self.systemVxoaIPSLATemp(conf_ipsla=False, conf_multiple_ipsla=True, check_ipsla_state=True,
                                 check_action=True,change_int_state=False, delete_ipsla=True,
                                 route_label_name=self.route_labels[1],ipsla_condition=self.ipsla_condition,route_check=True,
                                 expected_subnet=self.static_route,route_label_alarm=True)


    def tearDown(self):
        self.step.genStep('Tear Down')
        self.upInterfaceForPort()
        self.upInterfaceForPing()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteStaticRouteOnSP(sp=self.sp, prefix=self.static_route, routeLabel=self.route_labels[1])
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')
