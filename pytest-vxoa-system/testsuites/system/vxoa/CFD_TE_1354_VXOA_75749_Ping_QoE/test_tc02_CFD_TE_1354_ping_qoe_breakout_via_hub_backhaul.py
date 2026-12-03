import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_app_express_te_1354_temp import AppExpressTe1354Temp

pytestmark = [
    pytest.mark.test_CFD_TE_1354_VXOA_75749_ping_qoe,
    pytest.mark.test_tc02_CFD_TE_1354_ping_qoe_breakout_via_hub_backhaul
]
class Test02CfdTe1354PingQoeBreakoutViaHubBackhaul(AppExpressTe1354Temp, TestCase):
    """
    VXOA-78837: Ping QOE doesn't send ping packet from dual stack (DHCPv4 + SLAAC) interface - 2. Internet Traffic BreakOut via HUB (Backhaul).
    author: mchavda
    Category/group: Application classification
    Feature:AppExpress ping_qoe
    CFD: VXOA-75749 and TE-1354
    Supported version: 9.4.3.x+
    Steps:
    Step-1: Update labels for lan0 and lan2 interface to NoLabel and Voice respectively on ECVB
    Step-2: Configure peer priority to 5 with peer as ECVA on ECVB
    Step-3: Configure dhcpv4_slaac dual stack with fwmode statefull+snat for wan0 interface on ECVA
    Step-4: Configure dhcpv4_slaac dual stack with fwmode allow all for wan0 interface on ECVB
    Step-5: Create BIO with backhaul and breakout locally and apply it on ECVA & ECVB
    Step-6: Verify Passthrough tunnel status for INET2 label interface on ECVB
    Step-7: Add default subnet for wan0:1 interface with metric 40 on ECVB
    Step-8: Create app express group and apply it to ECVB
    Step-9: Verify app express group summary transport to backhaul & then breakout(Passthrough_INET2_Catchall) on ECVA
    Step-10: Add default route pointing to lan2 interface on TGB1
    Step-11: Verify ping traffic pointing application url
    Step-12: Send curl traffic using test2_curl_url.sh file and verify the trageted QOE as Excellent on appExpress summary page
    Step-13: Clean up all config in the teardown
    """

    def init(self):
        self.ecva_catchall = "to_{}_{}".format(self.spa['name'], self.BIO1)
        self.ecvb_catchall = "to_{}_{}".format(self.spb['name'], self.BIO1)
        self.ecvc_catchall = "to_{}_{}".format(self.spc['name'], self.BIO1)
        self.ecva_pt_inet2_catchall = "Passthrough_{}_{}".format(self.label_INET2, self.BIO1)
        self.ecva_pt_inet1_catchall = "Passthrough_{}_{}".format(self.label_INET1, self.BIO1)
        self.ports = None

    def test_tc02_CFD_TE_1354_ping_qoe_breakout_via_hub_backhaul(self):

        self.update_deployment_profile(sp=self.spb, all_update=False, label_update=True, interfaces=["lan0", "lan2"],
                                       labels=[self.dep_labels[4], self.all_lan_labels[0]])
        peer_prio_data = {self.spa["name"]: {"priority": 5, "metric": 0}}
        self.config_peer_priority(self.spb, peer_data=peer_prio_data)
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.spa, wan_intf='wan0', ipv4_label=self.label_INET2,
                                                     ipv6_label=self.label_MPLS1, fw_mode=self.fw_mode_statefull_snat)
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.spb, wan_intf='wan0', ipv4_label=self.label_INET2,
                                                     ipv6_label=self.label_MPLS1, fw_mode=self.fw_mode_allow_all)
        BIOdetail = {'name': self.BIO1,
                     "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []},
                     'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                     'boostTraffic': False,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET2, self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_" + self.BIO1 + "\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.spa, self.spb])
        self.verify_passthrough_tunnels_status(appliance_name=self.spa['name'], limit="20",
                                               tunnel_name=self.ecva_pt_inet2_catchall, expected_status="Up - Active")
        overlay_data = self.get_overlay_configs()
        overlay_id = overlay_data[0]['id']
        self.del_subnets(self.spb)
        self.add_subnet(self.spa, self.default_subnet, self.ecva_wan0_nexthop, "default", metric=40)
        self.create_app_express_group(name=self.app_group_name2, overlayId=overlay_id, src_loopback=self.label_Voice,
                                      eligibleTransportPaths=['backhaul_via_overlay'],
                                      targetQoE=self.qoe_excellent.upper(), appExpressApps=self.test2_apps,
                                      segement="Default")
        apply_app_exp_data2 = [{"nePk": self.ecvb_nepk, "appExpressGroupName": self.app_group_name2}]
        self.apply_app_express_groups(apply_app_exp_data2)
        self.verify_app_express_group_summary(self.src_sess2, self.test2_urls, self.ecvb_nepk, self.test2_apps,
                                              self.ecva_catchall)
        time.sleep(60)
        self.resetFlows([self.spsession[self.spa['name']], self.spsession[self.spb['name']]])
        self.src_sess2.execute("nohup ping -I eth1 {} &".format(self.ping_url_gotomeeting))
        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ecva_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ecva_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ecva_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'}]
        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN1'}]
        expected_flow_details3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value':
                self.ecva_pt_inet2_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value':
                self.ecva_pt_inet2_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'wan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'wan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value':
                "{} ({},wan0:1)".format(self.ecva_pt_inet2_catchall, self.ecva_wan0_nexthop)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN2'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_domain=self.flow_ping_domain2, sp=self.spb,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))
        self.flow_index = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_domain=self.flow_ping_domain2, sp=self.spa,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_domain=self.flow_ping_domain2, sp=self.spa,
                                          multiple_details=True, expected_flow_details=expected_flow_details3))
        self.src_sess2.execute(
            "kill -9 `ps -ef | grep -e ping -e iperf -e curl -e openssl | grep -v color | awk '{print $2}'`")
        self.send_traffic(self.src_sess2, traffic_file=self.traffic_test2, itr=3)
        self.verify_app_express_group_state(self.src_sess2, self.traffic_test2, self.ecvb_nepk, self.test2_apps,
                                            self.app_group_name2, self.ecva_catchall, target_qoe=self.qoe_excellent)

    def tearDown(self):
        self.step.genStep("Teardown the testcase")
        try:
            self.apply_app_express_groups([])
            self.removeBIO()
            self.delete_app_express_group("test2")
            self.remove_peer_priority([self.spb])
            self.config_static_ip_on_wan_intf(self.spa, self.tb_params["ECVA-WAN0"],
                                              self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf="wan0", version=4,
                                              label_id="")
            self.config_static_ip_on_wan_intf(self.spa, self.tb_params["ECVA-WAN1"],
                                              self.tb_params["ECVA-WAN1-NEXTHOP"], wan_intf="wan1", version=4,
                                              label_id="")
            self.config_static_ip_on_wan_intf(self.spb, self.tb_params["ECVB-WAN0"],
                                              self.tb_params["ECVB-WAN0-NEXTHOP"], wan_intf="wan0", version=4,
                                              label_id="")
            time.sleep(30)
            self.src_sess2.execute("ip route del default via {} dev eth1".format(self.tb_params['ECVB-LAN2']))
            self.src_sess2.execute("ip route add default via {} dev eth0".format(
                self.tb_params['MGMT0-GATEWAY']))
            self.del_subnets(self.spa)
            self.src_sess2.execute(
                "kill -9 `ps -ef | grep -e ping -e iperf -e curl -e openssl | grep -v color | awk '{print $2}'`")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
