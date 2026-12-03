import lab_credentials
import pytest
from ipaddress import ip_network
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_023_monitor_static_iaas_routes_and_hub_received_routes_with_two_route_labels
              ]


class TestMonitorSaticIaasRoutesAndHubReceivedRoutesWithTwoRouteLabels(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7795: Monitor Static IaaS Routes and Hub-Received Routes with Two Route Labels
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Configure VRRP on HA appliances using the Orchestrator REST API.
    2. Create multiple Route Labels using API and verify their configuration on the appliances.
    3. Enable subnet sharing per VRF and configure the hub appliance.
    4. Create an overlay network with a specific route label and configure IPSLA rule destination.
    5. Add static routes on the hub and spoke appliances, each with a different route label and interface.
    6. Verify that the correct routes are learned on both hub and spoke appliances.
    7. Configure IPSLA to monitor the spoke route label/interface and verify the state is Up.
    8. Simulate a failure by shutting down the monitored interface and verify:
       - The hub no longer learns the spoke routes (learned_route=False).
    9. Restore the interface and verify via CLI/API that the hub learns the spoke routes again.
    10. Clean up by removing static routes, route labels, and VRRP configuration, and restoring interface state.
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tgd', 'autofeat3-tge']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.monitor_type = 'ip-monitor'
        self.ipsla_interface = ["wan1","wan0"]
        self.metric_comb = "metric-or"
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "20"]
        self.rtt_thresh = ["10", "20"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = 'eth3'
        self.static_route = str(ip_network(f'{self.tgs[1]["datapath_ip"]}/24', strict=False))
        self.expected_alarm = 3
        self.remote_ip = self.tgs[1]['datapath_ip']
        self.ipsla_source = "interface"
        self.static_route_hub = [(lab_credentials.get('ip_1646') + "/24"),(lab_credentials.get('ip_2925') + "/24"), (lab_credentials.get('ip_2926') + "/24"), (lab_credentials.get('ip_2927') + "/24")]
        self.static_route_spoke = [(lab_credentials.get('ip_1647') + "/24"),(lab_credentials.get('ip_2999') + "/24"), (lab_credentials.get('ip_3000') + "/24"), (lab_credentials.get('ip_3001') + "/24")]
        self.hub_next_hop = self.tb_params['Inet_gw']
        self.spoke_next_hop = self.tb_params['WANEM_DPIP3']
        self.HA_appliances = self.drive_data['HA_appliances']
        self.vrrp_vip_address = self.drive_data['vrrp_vip_address'][0]
        self.vrrp_rest_type = 'sp'
        self.vrrp_priority = int(self.drive_data['vrrp_priority'][0])
        self.vrrp_interface = self.drive_data['vrrp_interface'][0]
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": self.vrrp_interface,
                    "enable": "Up",
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": self.vrrp_interface,
                    "enable": "Up",
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default"
                }
            }
        }
        self.sp=self.sps[2]


    def test_023_monitor_static_iaas_routes_and_hub_received_routes_with_two_route_labels(self):
        self.configVRRPByRest(sps=self.HA_appliances, exp_cfg=self.vrrp_cfg)
        self.route_labels = ['Hub-Label', 'INET-Label', 'Spoke-Label']
        self.enable_subnet_sharing_per_vrf()
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.hub_app_ne = self.app_ne[self.sps[0]['name']]
        self.configHubAppliance(app_ne=self.hub_app_ne)
        self.createOverlayNetworkWithRoutelabel(overlay_name="test_ipsla_rule", route_label_name=self.route_labels[1],
                                                hub_app_ne=self.hub_app_ne)
        self.configIPSLARuleDestination(route_label_name=self.route_labels[0])
        time.sleep(60)
        self.verifyIPSLAStateOfOverlay(routeLabel=self.route_labels[0], exp_state="Up", sp=self.sp)
        self.addStaticRouteOnSP(sp=self.sps[0], prefix=self.static_route_hub, nexthop=self.hub_next_hop,
                               intf=self.ipsla_interface[0], routeLabel=self.route_labels[0])
        self.addStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route_spoke, nexthop=self.spoke_next_hop,
                               intf=self.ipsla_interface[1], routeLabel=self.route_labels[1])
        time.sleep(60)
        self.verifyRoutesOnSP(sp=self.sps[0], expected_subnet=self.static_route_spoke)
        self.verifyRoutesOnSP(sp=self.sps[2], expected_subnet=self.static_route_hub)
        self.routeLabelId = self.fetchRouteLabelId(route_label_name=self.route_labels[0])

        self.configIPSLAForPing(sp=self.sp, routeLabel=self.route_labels[0],interface=self.ipsla_interface[1])
        self.checkIPSLAState(sess=self.allspsessions[2], expected="Up")
        self.shutdownInterfaceForPort(int=self.ipsla_interface[1], sess=self.allspsessions[2])
        time.sleep(30)
        self.verifyRoutesOnSP(sp=self.sps[0], expected_subnet=self.static_route_spoke,learned_route=False)
        self.upInterfaceForPort(int=self.ipsla_interface[1], sess=self.allspsessions[2])
        time.sleep(60)
        self.verifyRoutesOnSP(sp=self.sps[0], expected_subnet=self.static_route_spoke)

    def tearDown(self):
        self.step.genStep('Tear Down')
        self.src_sess.execute("pkill ping")
        self.upInterfaceForPort(int=self.ipsla_interface[1],sess=self.allspsessions[2])
        self.upInterfaceForPing()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteStaticRouteOnSP(sp=self.sps[0], prefix=self.static_route_hub, routeLabel=self.route_labels[0])
        self.deleteStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route_spoke, routeLabel=self.route_labels[1])
        self.deleteRouteLabels()
        self.deleteVRRPByRest(sps=self.HA_appliances)
        self.step.genInfo('Test Completed Successfully')
