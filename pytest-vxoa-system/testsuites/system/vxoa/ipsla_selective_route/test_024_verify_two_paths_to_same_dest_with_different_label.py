import pytest
from ipaddress import ip_network
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_024_verify_two_paths_to_same_dest_with_different_label
              ]


class TestTwoPathsToSameDestWithDiffLabel(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7786: Verify Two Paths to Same Destination with Different Route Labels
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels in the Orchestrator and verify their configuration on the appliance.
    2. Add two static routes to the same destination prefix on the appliance, each with a different interface and route label.
    3. Configure IPSLA to monitor both paths using the created route labels.
    4. Send traffic and verify that it flows through the primary path/interface as expected.
    5. Simulate a failure by shutting down the primary interface and verify that:
       - IPSLA detects the failure and updates the state to Down for the affected route label.
       - Traffic is rerouted to the secondary path/interface with the secondary route label.
    6. Restore the primary interface and verify that:
       - IPSLA state returns to Up for both route labels.
       - Traffic resumes on the primary path/interface.
    7. Clean up by removing static routes, route labels, and restoring interface state.
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tgd', 'autofeat3-tge']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.monitor_type = 'port-monitor'
        self.ipsla_interface = ["wan0","wan2"]
        self.metric_comb = "metric-or"
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "20"]
        self.rtt_thresh = ["10", "20"]
        self.reach_thresh2 = ["3", "20"]
        self.loss_thresh2 = ["10", "20"]
        self.rtt_thresh2 = ["10", "20"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = ['eth3', 'eth5']
        self.static_route = str(ip_network(f'{self.tgs[1]["datapath_ip"]}/24', strict=False))
        self.expected_alarm = 3
        self.remote_ip = self.tgs[1]['datapath_ip']
        self.multiple_ipsla_state_expected = {'MGR_ip-monitor_3': 'Down', 'MGR_ip-monitor_4': 'Up'}
        self.changed_multiple_ipsla_state_expected = {'MGR_ip-monitor_3': 'Up', 'MGR_ip-monitor_4': 'Up'}
        self.multiple_ipsla_combination = "pingping"
        self.ipsla_manager_list = ["MGR_ip-monitor_3", "MGR_ip-monitor_4"]
        self.ipsla_source = "interface"

    def test_024_verify_two_paths_to_same_dest_with_different_label(self):
        self.route_labels = ['Primary', 'Secondary', 'Spoke-Label', 'test-Label']
        self.src_sess = self.tgs[0]['tgsess']
        self.src_ip = self.tgs[0]['datapath_ip']
        self.dst_ip = self.tgs[1]['datapath_ip']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.addStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route, nexthop=self.tb_params['WANEM_DPIP3'],
                               intf=self.ipsla_interface[0], routeLabel=self.route_labels[0])
        self.addStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route, nexthop=self.tb_params['WANEM_eth5_IP'],
                               intf=self.ipsla_interface[1], routeLabel=self.route_labels[1])
        self.routeLabelId = self.fetchRouteLabelId(route_label_name=self.route_labels[0])
        self.configMultipleIPSLAForPing(sp=self.sp, routeLabel=self.route_labels[0:2])
        self.src_sess.execute("pkill ping")
        self.allspsessions[2].execute("active-flows reset-all")
        time.sleep(30)
        self.sendallTraffic(src=self.tgs[0]['name'], dst=self.tgs[1]['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip, ping=True)
        time.sleep(180)
        self.verifyFlow(sp=self.sps[2], src_ip=self.src_ip, dst_ip=self.dst_ip, inet_traffic=False,
                        interface=self.ipsla_interface[0])
        self.shutdownInterfaceForPort(int=self.ipsla_interface[0], sess=self.allspsessions[2])
        time.sleep(10)
        self.checkIPSLAState(sess=self.allspsessions[2], expected="Down")
        self.checkRouteLabelState(sp=self.sps[2], routeLabelId=self.routeLabelId, expected_state="Down",
                                  route_label_name=self.route_labels[0])
        self.verifyFlow(sp=self.sps[2], src_ip=self.src_ip, dst_ip=self.dst_ip, inet_traffic=False,
                        interface=self.ipsla_interface[1])
        self.upInterfaceForPort(int=self.ipsla_interface[0], sess=self.allspsessions[2])
        time.sleep(180)
        self.checkIPSLAState(sess=self.allspsessions[2], expected="Up", multiple_ipsla_state_expected=self.changed_multiple_ipsla_state_expected)
        self.checkRouteLabelState(sp=self.sps[2], routeLabelId=self.routeLabelId, expected_state="Up",
                                  route_label_name=self.route_labels[0])
        self.verifyFlow(sp=self.sps[2], src_ip=self.src_ip, dst_ip=self.dst_ip, inet_traffic=False,
                        interface=self.ipsla_interface[0])
        self.src_sess.execute("pkill ping")
        self.allspsessions[2].execute("active-flows reset-all")

    def tearDown(self):
        self.step.genStep('Tear Down')
        self.src_sess.execute("pkill ping")
        self.upInterfaceForPort(int=self.ipsla_interface[0],sess=self.allspsessions[2])
        self.upInterfaceForPing()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteStaticRouteOnSP(sp=self.sp, prefix=self.static_route, routeLabel=self.route_labels[1])
        self.deleteRouteLabels()
        self.cleanup_overlays()
        self.step.genInfo('Test Completed Successfully')
