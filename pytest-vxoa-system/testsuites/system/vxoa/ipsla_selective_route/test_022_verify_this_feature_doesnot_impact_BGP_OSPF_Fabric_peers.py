import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
    pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
    pytest.mark.test_022_verify_this_feature_doesnot_impact_BGP_OSPF_Fabric_peers
]
class TestVerifyThisFeatureDoesNotImpactBGPOSPFFabricPeers(SystemVxoaIPSLASelectiveRouteTemp, TestCase):
    """
    SPATMN-7784: Verify that IPSLA tunnel down action does not impact BGP/OSPF/Fabric peerings or routes.
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels using API and verify their configuration on the appliance.
    2. Create an overlay network with a route label and configure the hub appliance.
    3. Add static routes with a route label and enable subnet sharing per VRF.
    4. Configure IPSLA to monitor a tunnel interface and associate it with a route label.
    5. Simulate tunnel down action via IPSLA and verify:
       - BGP, OSPF, and Fabric peerings remain established and are not impacted.
       - BGP/OSPF/Fabric routes are not withdrawn or impacted by the IPSLA action.
       - Only the monitored route label and associated static route are affected as expected.
    6. Clean up by restoring interface state, removing static routes, and deleting route labels and overlays.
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
        self.static_route = [(lab_credentials.get('ip_1367') + "/24"), (lab_credentials.get('ip_2652') + "/24")]
        self.expected_action = "bgp"
        self.expected_alarm = 2




    def test_022_verify_this_feature_doesnot_impact_BGP_OSPF_Fabric_peers(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.hub_app_ne = self.getAppliance_ID()[self.sps[0]['name']]
        self.configHubAppliance(app_ne=self.hub_app_ne)
        self.createOverlayNetworkWithRoutelabel(overlay_name="test_ipsla_rule", route_label_name=self.route_labels[1],
                                                hub_app_ne=self.hub_app_ne)
        self.configIPSLARuleDestination(route_label_name=self.route_labels[0])
        time.sleep(90)
        self.verifyIPSLAStateOfOverlay(routeLabel=self.route_labels[0], exp_state="Up", sp=self.sp)
        self.addStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route, routeLabel=self.route_labels[1])
        self.enable_subnet_sharing_per_vrf()
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True,create_vti=True, create_bgp=True, bgp_route_check=True, change_int_state=True, check_action=True, delete_ipsla=True,
                                 route_label_name=self.route_labels[1], route_label_alarm=True,
                                 route_check=True, expected_subnet=self.static_route,
                                 )
        self.expected_action = "alarm"


    def tearDown(self):
        self.step.genStep('Tear Down')
        self.upInterfaceForPort()
        self.upInterfaceForPing()
        self.cleanup_overlays()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteStaticRouteOnSP(sp=self.sp, prefix=self.static_route, routeLabel=self.route_labels[1])
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')