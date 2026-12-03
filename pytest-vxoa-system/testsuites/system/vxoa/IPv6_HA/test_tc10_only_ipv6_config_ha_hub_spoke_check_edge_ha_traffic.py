import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.single_stack_ipv6_edge_HA,
    pytest.mark.single_stack_ipv6_edge_HA_mini,
    pytest.mark.test_tc10_only_ipv6_config_ha_hub_spoke_check_edge_ha_traffic
]
class TestVrfOnlyIpv6ConfigHaHubSpokeCheckEdgeHaTraffic(SystemVxoaIPv6HaSegmentationTemp, TestCase):
    """
    SPATMN-7874: Check the edge HA behaviour with traffic for Dual stack dynamic/static edge HA and traffic works for end-to-end traffic (hub topology), Check the edge HA behaviour with traffic for Dual stack dynamic/static edge HA and traffic works for local breakout traffic (hub topology) with Internet label in the backup appliance
    Testcase: TC_9
    author: mchavda
    Category/group: vxoa_vrf_single_stack_ipv6_edge_HA
    Feature: Single stack IPv6 Edge HA
    Supported version: 9.6.0 & above
    Test steps:
        1. Configure deployment page with default vrf, label and firewall mode for all ECVA, ECVB, ECVC appliances.
        2. Create IPv6 HA group between ECVA and ECVB appliances.
        3. Configure VRRP on HA appliances and verify expected vrrp state on the ECVA and ECVB appliances.
        4. Create BIO catchall overlay with internet breakout policy and apply it on ECVA, ECVB, ECVC appliances.
        5. Verify expected Tunnels are up on all appliances.
        6. Verify expected passthrough tunnels on ECVA appliance.
        7. Verify inbound port forwarding rules on HA appliances.
        8. Verify built-in policies on HA appliances.
        9. Verify end to end traffic flow between TGA1->ECVA to ECVC->TGC3.
        10. Fetch google IPv6 address by pinging google.com from TGA1.
        11. Verify local internet breakout traffic from TGA1 appliance.
        12. Repeat steps 2 to 11 for removing and re-adding HA group.
        13. Cleanup the configuration.
    """

    def init(self):
        self.MPLS1v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][5]]
        self.INET1v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][6]]
        self.MPLS2v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][7]]
        self.INET2v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][8]]
        self.interfaces_lan0 = [self.apply_vrf_interface1]
        self.interfaces_lan2 = [self.apply_vrf_interface2]
        self.zones = [self.default_zone]
        # self.ecvd_intfs = [self.dep_interfaces[3], self.dep_interfaces[0]]
        # self.ecvd_labels = [self.all_lan_labels[0], self.all_wan_labels[5]]
        # self.ecvd_fwmodes = [self.dep_fwmodes[3], self.dep_fwmodes[0]]

    def test_tc10_only_ipv6_config_ha_hub_spoke_check_edge_ha_traffic(self):
        self.config_hub()
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_lan0,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=self.interfaces_lan2,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.update_deployment_profile_vrf(self.sp4, only_vrf_update=True, interfaces=self.interfaces_lan0,
                                           vrfs=[self.default_seg], zones=self.zones)
        time.sleep(60)

        self.createIpv6HAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], app1_lan_ha_ips=[],
                               app1_wan_ha_ips=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[])

        self.config_vrrp(self.nepk1, self.vrrp_data)
        self.config_vrrp(self.nepk2, self.vrrp_data)
        self.verify_vrrp_state(self.nepk1, expected_mode="master")
        self.verify_vrrp_state(self.nepk2, expected_mode="backup")

        BIOdetail = {'name': self.Catchall,
                     'topology': {"topologyType": 2},
                     'wanPorts': {"primary": [self.MPLS1v6, self.INET1v6], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET1v6], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2, self.sp3, self.sp4])

        self.verifyTunnelsUpCount(self.sp1, expected_tunnels=3)
        self.verifyTunnelsUpCount(self.sp2, expected_tunnels=3)
        self.verifyTunnelsUpCount(self.sp3, expected_tunnels=4)
        self.verifyTunnelsUpCount(self.sp4, expected_tunnels=2)

        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel="Passthrough_INET1v6_Catchall")
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel="Passthrough_MPLS1v6_Catchall")
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel="Passthrough_INET1v6_ForHA")
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel="Passthrough_MPLS1v6_ForHA")

        sp1_ipf = [{"srcSubnet": "::/0", "destSubnet": self.tb_params["ECVA-WAN0-V6"] + "/128"},
                   {"srcSubnet": "::/0", "destSubnet": self.drive_data["ecva_wan1_dhcpv6"][0] + "/128"}]
        sp2_ipf = [{"srcSubnet": "::/0", "destSubnet": self.tb_params["ECVB-WAN0-V6"] + "/128"}]
        self.verify_inbound_port_forwarding_rule(self.nepk1, sp1_ipf)
        self.verify_inbound_port_forwarding_rule(self.nepk2, sp2_ipf)

        sp1_built_in_policies = [{"priority": "65299", "action": "Passthrough_INET1v6_ForHA",
                                  "comment": "EdgeHA: Policy determined by peer"},
                                 {"priority": "65300", "action": "Passthrough_MPLS1v6_ForHA",
                                  "comment": "EdgeHA: Policy determined by peer"}]
        sp2_built_in_policies = [{"priority": "65300", "action": "Passthrough_MPLS2v6_ForHA",
                                  "comment": "EdgeHA: Policy determined by peer"}]
        self.verify_built_in_policies(self.nepk1, sp1_built_in_policies)
        self.verify_built_in_policies(self.nepk2, sp2_built_in_policies)

        sp_tunnel_sub = "to_SQA-AUTO27-ECV"
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_dst_v6ip3)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_v6ip4)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': "20001 (ACL: 1000)"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmpv6'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp_tunnel_sub,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp_tunnel_sub,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp_tunnel_sub,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default (0)'}]

        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_dst_v6ip3)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_v6ip4)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': "Enforce Overlay ({})".format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmpv6'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp_tunnel_sub,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp_tunnel_sub,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp_tunnel_sub,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0',
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Allowed by peer'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default (0)'}]
        self.step.genStep("Verify that traffic flows after adding security policy")
        self.sendallTraffic(src=self.traffic_dst3, dst=self.traffic_dst4, src_ip=self.flow_dst_v6ip3,
                            dst_ip=self.flow_dst_v6ip4, ping=True, tcp_ports=[], udp_ports=[], ipv6_traffic=True)
        time.sleep(40)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_v6ip3, dst_ip=self.flow_dst_v6ip4, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_v6ip3, dst_ip=self.flow_dst_v6ip4, sp=self.sp4, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))

        self.google_v6ip = self.extract_ipv6_from_ping_output(self.src_sess1)
        self.step.genInfo("Google IPv6 address extracted: {}".format(self.google_v6ip))
        sp1_pt_tunnel = "Passthrough_INET1v6_{}".format(self.Catchall)
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_dst_v6ip3)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.google_v6ip)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': "20001 (ACL: 1000)"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmpv6'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp1_pt_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp1_pt_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp1_pt_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default (0)'}]

        self.sendallTraffic(src=self.traffic_dst3, dst=self.traffic_dst4, src_ip=self.flow_dst_v6ip3,
                            dst_ip="google.com", ping=True, tcp_ports=[], udp_ports=[], ipv6_traffic=True)
        time.sleep(30)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_v6ip3, dst_ip=self.google_v6ip, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))

    def after(self):
        self.removeBIO()
        self.deleteHAgroup()
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_lan0,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=self.interfaces_lan2,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.delete_vrrp(self.nepk1)
        self.delete_vrrp(self.nepk2)
        self.unconfig_hub()
