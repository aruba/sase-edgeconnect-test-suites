import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_app_express_te_1354_temp import AppExpressTe1354Temp

pytestmark = [
    pytest.mark.test_CFD_TE_1354_VXOA_75749_ping_qoe,
    pytest.mark.test_tc03_CFD_TE_1354_ping_qoe_breakout_via_hub_backhaul_then_local_breakout
]
class Test03CfdTe1354PingQoeBreakoutViaHubBackhaulThenLocalBreakout(AppExpressTe1354Temp, TestCase):
    """
    VXOA-78838: Ping QOE doesn't send ping packet from dual stack (DHCPv4 + SLAAC) interface - 3. Internet Traffic BreakOut via HUB (Backhaul) + local BreakOut.
    author: mchavda
    Category/group: Application classification
    Feature:AppExpress ping_qoe
    CFD: VXOA-75749 and TE-1354
    Supported version: 9.4.3.x+
    Steps:
    Step-1: ECVA is HUB which is already configure in setup testcase
    Step-2: Update labels for lan0 interface to Voice on ECVC
    Step-3: Configure peer priority to 5 with peer as ECVA on ECVC
    Step-4: Configure dhcpv4_slaac dual stack with fwmode statefull+snat for wan0 interface on ECVA
    Step-5: Remove label for wan1 interface on ECVA
    Step-6: Configure dhcpv4_slaac dual stack with fwmode allow all for wan0 interface on ECVC
    Step-7: Create BIO with backhaul and breakout locally and apply it on ECVA & ECVC
    Step-8: Verify Passthrough tunnel status for INET2 label interface on ECVA
    Step-9: Add default subnet for wan0:1 interface with metric 40 on ECVA
    Step-10: Create app express group and apply it to ECVC
    Step-11: Verify app express group summary transport to backhaul & then breakout at hub(Passthrough_INET2_Catchall) on ECVA
    Step-12: Add default route pointing to lan0 interface on TGC1
    Step-13: Verify ping traffic pointing application url
    Step-14: Send curl traffic using test3_curl_url.sh file and verify the Targeted QOE as Best Effort on appExpress summary page
    Step-15: Clean up all config in the teardown
    """

    def init(self):
        self.ecva_catchall = "to_{}_{}".format(self.spa['name'], self.BIO1)
        self.ecvb_catchall = "to_{}_{}".format(self.spb['name'], self.BIO1)
        self.ecvc_catchall = "to_{}_{}".format(self.spc['name'], self.BIO1)
        self.ecva_pt_inet2_catchall = "Passthrough_{}_{}".format(self.label_INET2, self.BIO1)
        self.ecva_pt_inet1_catchall = "Passthrough_{}_{}".format(self.label_INET1, self.BIO1)
        self.ports = None

    def test_tc03_CFD_TE_1354_ping_qoe_breakout_via_hub_backhaul_then_local_breakout(self):

        self.update_deployment_profile(sp=self.spc, all_update=False, label_update=True, interfaces=["lan0"],
                                       labels=[self.all_lan_labels[0]])
        peer_prio_data = {self.spa["name"]: {"priority": 5, "metric": 0}}
        self.config_peer_priority(self.spc, peer_data=peer_prio_data)

        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.spa, wan_intf='wan0', ipv4_label=self.label_INET2, ipv6_label=self.label_MPLS1,
                                                     fw_mode=self.fw_mode_statefull_snat)
        time.sleep(10)
        self.config_static_ip_on_wan_intf(self.spa, self.tb_params["ECVA-WAN1"],
                                          self.tb_params["ECVA-WAN1-NEXTHOP"], wan_intf="wan1", version=4,
                                          label_id="")
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.spc, wan_intf='wan0', ipv4_label=self.label_LTE,
                                                     ipv6_label=self.label_MPLS1, fw_mode=self.fw_mode_allow_all)
        BIOdetail = {'name': self.BIO1,
                     "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []},
                     'wanPorts': {"primary": [self.MPLS1, self.LTE], "backup": []},
                     'boostTraffic': False,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET2, self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_" + self.BIO1 + "\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.spa, self.spc])
        time.sleep(30)
        self.verify_passthrough_tunnels_status(appliance_name=self.spa['name'], limit="20",
                                               tunnel_name=self.ecva_pt_inet2_catchall, expected_status="Up - Active")
        self.del_subnets(self.spa)
        self.add_subnet(self.spa, self.default_subnet, self.ecva_wan0_nexthop, "default", metric=40)
        overlay_data = self.get_overlay_configs()
        overlay_id = overlay_data[0]['id']
        self.create_app_express_group(name=self.app_group_name3, overlayId=overlay_id, src_loopback=self.label_Voice,
                                      eligibleTransportPaths=['backhaul_via_overlay', 'local_breakout'],
                                      targetQoE="BEST_EFFORT", appExpressApps=self.test3_apps, segement="Default")
        apply_app_exp_data3 = [{"nePk": self.ecvc_nepk, "appExpressGroupName": self.app_group_name3}]
        self.apply_app_express_groups(apply_app_exp_data3)
        self.verify_app_express_group_summary(self.dst_sess1, self.test3_urls, self.ecvc_nepk, self.test3_apps,
                                              self.ecva_catchall)
        self.dst_sess1.execute("ip route del default via {} dev eth0".format(self.tb_params['MGMT0-GATEWAY']))
        self.dst_sess1.execute("ip route add default via {} dev eth1".format(self.tb_params['ECVC-LAN0']))
        time.sleep(30)
        self.dst_sess1.execute("nohup ping -I eth1 {} &".format(self.ping_url_salesforce))
        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_dst_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ecva_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ecva_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ecva_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}]
        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_dst_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ecvc_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ecvc_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ecvc_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN1'}]
        expected_flow_details3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_dst_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.ecva_pt_inet2_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.ecva_pt_inet2_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'wan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'wan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value':
                "{} ({},wan0:1)".format(self.ecva_pt_inet2_catchall, self.ecva_wan0_nexthop)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN2'}]
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_domain=self.flow_ping_domain3, sp=self.spc,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))
        self.flow_index = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_domain=self.flow_ping_domain3, sp=self.spa,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_domain=self.flow_ping_domain3, sp=self.spa,
                                          multiple_details=True, expected_flow_details=expected_flow_details3))
        self.send_traffic(self.dst_sess1, traffic_file=self.traffic_test3, itr=3)
        self.verify_app_express_group_state(self.dst_sess1, self.traffic_test3, self.ecvc_nepk, self.test3_apps,
                                            self.app_group_name3, self.ecva_catchall, target_qoe="Best Effort")

    def tearDown(self):
        self.step.genStep("Teardown the testcase")
        try:
            self.apply_app_express_groups([])
            self.removeBIO()
            self.delete_app_express_group("test3")
            self.remove_peer_priority([self.spc])
            self.config_static_ip_on_wan_intf(self.spa, self.tb_params["ECVA-WAN0"],
                                              self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf="wan0", version=4,
                                              label_id="")
            self.config_static_ip_on_wan_intf(self.spc, self.tb_params["ECVC-WAN0"],
                                              self.tb_params["ECVC-WAN0-NEXTHOP"], wan_intf="wan0",
                                              version=4, label_id="")
            self.dst_sess1.execute("ip route del default via {} dev eth1".format(self.tb_params['ECVC-LAN0']))
            self.dst_sess1.execute("ip route add default via {} dev eth0".format(
                self.tb_params['MGMT0-GATEWAY']))
            self.del_subnets(self.spa)
            self.dst_sess1.execute(
                "kill -9 `ps -ef | grep -e ping -e iperf -e curl -e openssl | grep -v color | awk '{print $2}'`")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
