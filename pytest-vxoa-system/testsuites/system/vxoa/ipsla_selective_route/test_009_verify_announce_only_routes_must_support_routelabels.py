import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_009_verify_announce_only_routes_must_support_routelabels
              ]


class TestVerifyAnnounceOnlyRoutesMustSupportRoutelabels(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7771: Verify Announce-Only Routes Must Support Route Labels
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>

    Topology:
    - Orchestrator (GMS)
    - Device Under Test (DUT): autofeat3-ecvc
    - WAN Emulator: WANem
    - The IPSLA source is 'interface' (see self.ipsla_source)
    - Other appliances (ecva, ecvb, ecvd, tge) are present but not directly involved in this test
    - The static route and route label are configured on ecvc and monitored via interface

    Topology Diagram (skeleton):

        [ecvc] (DUT)
              |
           [WANem]
              |
         (interface monitored by IPSLA)

    Test Steps:
    1. Use the Orchestrator API to create multiple route labels and push them to all appliances (ecva, ecvb, ecvc, ecvd).
    2. On the DUT (ecvc), verify via API/CLI that all route labels are present and correctly configured.
    3. Configure ecva as hub and create an overlay network with a route label (e.g., 'Hub-Label').
    4. Add a static default route (announce-only) with a route label on ecvc and verify it is learned by the spoke (ecvc).
    5. Configure IPSLA to monitor the route label/interface on ecvc and verify the state is Up.
    6. Send traffic and verify that internet flow is backhauled through ecvc (Backhaul policy).
    7. Simulate interface down (on ecvc) and verify:
       - IPSLA state transitions to Down.
       - Route label state is Down and the static route is withdrawn from the spoke.
       - Internet flow switches to Local breakout policy.
    8. Restore the interface and verify:
       - IPSLA and route label state return to Up.
       - Static route is relearned by the spoke.
       - Internet flow is backhauled again (Backhaul policy).
    9. Clean up by restoring interface state, removing static routes, route labels, and overlays.
    """
    def init(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.dst_ip = (lab_credentials.get('ip_0385'))
        self.static_route=("0.0.0.0/0")
        self.app_ne = self.getAppliance_ID()[self.sps[0]['name']]
        self.expected_alarm = 1
        self.monitor_type = 'ip-monitor'
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'ip-monitor'
        self.metric_comb = "metric-or"
        self.ipsla_source = "interface"
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "20"]
        self.rtt_thresh = ["10", "20"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]
        self.expected_alarm = 1
        self.ipsla_interface = "wan0"



    def test_009_verify_announce_only_routes_must_support_routelabels(self):
        self.init()
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.step.genStep("configure ecva as hub")
        self.configHubAppliance(app_ne=self.app_ne)
        self.createOverlayNetworkWithRoutelabel(overlay_name="test_ipsla_rule",route_label_name=self.route_labels[1],hub_app_ne=self.app_ne)
        self.configIPSLARuleDestination(route_label_name=self.route_labels[0])
        time.sleep(60)
        self.verifyIPSLAStateOfOverlay(routeLabel=self.route_labels[0],exp_state="Up",sp=self.sp)
        self.addStaticRouteOnSP(sp=self.sps[0],prefix=self.static_route,routeLabel=self.route_labels[1])
        time.sleep(30)
        self.routeLabelId = self.fetchRouteLabelId(route_label_name=self.route_labels[1])
        self.verifyStaticRouteOnSP(sp=self.sps[2],routeLabel=self.route_labels[1],expected_subnet=self.static_route)
        self.configIPSLAForInterface(sp=self.sps[0],interface=self.ipsla_interface,routeLabel=self.route_labels[1])
        self.src_sess.execute("pkill ping")
        self.allspsessions[3].execute("active-flows reset-all")
        time.sleep(30)
        self.sendallTraffic(src=self.tgs[0]['name'], dst=self.tgs[1]['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip, ping=True)
        time.sleep(30)
        self.verifyFlow(sp=self.sps[2],src_ip=self.src_ip, dst_ip=self.dst_ip,inet_traffic=True,Overlay_Inet_policy="Backhaul")
        self.shutdownInterfaceForPort(int=self.ipsla_interface,sess=self.allspsessions[0])
        time.sleep(10)
        self.checkIPSLAState(sess=self.allspsessions[0], expected="Down")
        self.checkRouteLabelState(sp=self.sps[0], routeLabelId=self.routeLabelId, expected_state="Down",
                                  route_label_name=self.route_labels[1])
        self.verifyStaticRouteOnSP(sp=self.sps[2], routeLabel=self.route_labels[1], expected_subnet=self.static_route, learn_Route=False)
        self.src_sess.execute("pkill ping")
        self.allspsessions[3].execute("active-flows reset-all")
        time.sleep(10)
        self.sendallTraffic(src=self.tgs[0]['name'], dst=self.tgs[1]['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip, ping=True)
        time.sleep(30)
        self.verifyFlow(sp=self.sps[2],src_ip=self.src_ip, dst_ip=self.dst_ip,inet_traffic=True,Overlay_Inet_policy="Local breakout")

        self.upInterfaceForPort(int=self.ipsla_interface,sess=self.allspsessions[0])
        self.src_sess.execute("pkill ping")
        self.allspsessions[3].execute("active-flows reset-all")
        time.sleep(10)
        self.checkIPSLAState(sess=self.allspsessions[0], expected="Up")
        self.checkRouteLabelState(sp=self.sps[0], routeLabelId=self.routeLabelId, expected_state="Up",
                                  route_label_name=self.route_labels[1])
        self.verifyStaticRouteOnSP(sp=self.sps[2], routeLabel=self.route_labels[1], expected_subnet=self.static_route)
        self.sendallTraffic(src=self.tgs[0]['name'], dst=self.tgs[1]['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip, ping=True)
        time.sleep(30)
        self.verifyFlow(sp=self.sps[2],src_ip=self.src_ip, dst_ip=self.dst_ip,inet_traffic=True,Overlay_Inet_policy="Backhaul")

    def tearDown(self):
        self.step.genStep('Tear Down')
        self.src_sess.execute("pkill ping")
        self.upInterfaceForPort(int=self.ipsla_interface,sess=self.allspsessions[0])
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sps[0])
        self.deleteStaticRouteOnSP(sp=self.sps[0],prefix=self.static_route)
        self.deleteRouteLabels()
        self.cleanup_overlays()
        self.step.genInfo('Test Completed Successfully')
