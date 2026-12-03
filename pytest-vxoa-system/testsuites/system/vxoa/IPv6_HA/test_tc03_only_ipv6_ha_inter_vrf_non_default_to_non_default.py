import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.single_stack_ipv6_edge_HA,
    pytest.mark.single_stack_ipv6_edge_HA_mini,
    pytest.mark.test_tc03_only_ipv6_ha_inter_vrf_non_default_to_non_default
]
class TestOnlyIpv6HaInterVrfNonDefaultToNonDefault(SystemVxoaIPv6HaSegmentationTemp, TestCase):
    """
    SPATMN-7867: Check the inter segment edge HA behaviour with traffic for IPv6 only dynamic/static edge HA and traffic works for end-to-end traffic (mesh topology), also traffic works for local breakout traffic (mesh topology) with Internet label in the primary appliance
    Testcase: TC_5, TC_6
    author: mchavda
    Category/group: vxoa_vrf_single_stack_ipv6_edge_HA
    Feature: Single stack IPv6 Edge HA
    Supported version: 9.6.0 & above
    Test steps:
        1. Configure lan0 interface on ECVA appliance in red vrf with default zone, lan2 interface on ECVC appliance in blue vrf with default zone.
        2. Create security policy to allow traffic between red to default vrf and red to blue vrf.
        3. Create intersegment DNAT rule to allow traffic from red segment to default segment on red VRF.
        4. Configure deployment page with label and firewall mode for all ECVA, ECVB, ECVC appliances.
        5. Create IPv6 HA group between ECVA and ECVB appliances.
        6. Configure VRRP on HA appliances and verify expected vrrp state on the ECVA (master) and ECVB (backup) appliances.
        7. Create BIO catchall overlay with internet breakout policy and apply it on ECVA, ECVB, ECVC appliances.
        8. Verify expected Tunnels are up on all appliances.
        9. Verify expected passthrough tunnels on ECVA appliance.
        10. Verify inbound port forwarding rules on HA appliances.
        11. Verify built-in policies on HA appliances.
        12. Verify end to end traffic flow between TGA1->ECVA to ECVC->TGC3.
        13. Fetch google IPv6 address by pinging google.com from TGA1->ECVA appliance.
        14. Verify local internet breakout traffic from TGA1->ECVA appliance.
        15. Cleanup the configuration.
    """

    def init(self):
        self.MPLS1v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][5]]
        self.INET1v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][6]]
        self.MPLS2v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][7]]
        self.INET2v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][8]]
        self.interfaces_lan0 = [self.apply_vrf_interface1]
        self.interfaces_lan2 = [self.apply_vrf_interface2]
        self.vrfs_red = [self.red_seg]
        self.vrfs_blue = [self.blue_seg]
        self.zones = [self.default_zone]

    def test_tc03_only_ipv6_ha_inter_vrf_non_default_to_non_default(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_lan0,
                                           vrfs=self.vrfs_red, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=self.interfaces_lan2,
                                           vrfs=self.vrfs_blue, zones=self.zones)

        self.addSecurityPolicy_vrf(src_zone=self.default_zone, dst_zone=self.default_zone, src_segment=self.red_seg,
                                   dst_segment=self.default_seg, action="allow")
        self.addSecurityPolicy_vrf(src_zone=self.default_zone, dst_zone=self.default_zone, src_segment=self.red_seg,
                                   dst_segment=self.blue_seg, action="allow")

        self.addIntersegment_DNAT(src_segment=self.red_seg, dst_segment=self.blue_seg, dst_ip=self.flow_dst_v6ip3+ "/128")
        time.sleep(60)

        self.createIpv6HAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], app1_lan_ha_ips=[],
                               app1_wan_ha_ips=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[])

        self.config_vrrp(self.nepk1, self.vrrp_data)
        self.config_vrrp(self.nepk2, self.vrrp_data)
        self.verify_vrrp_state(self.nepk1, expected_mode="master")
        self.verify_vrrp_state(self.nepk2, expected_mode="backup")

        BIOdetail = {'name': self.Catchall,
                     'wanPorts': {"primary": [self.MPLS1v6, self.INET1v6], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET1v6], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2, self.sp3])

        self.verifyTunnelsUpCount(self.sp1, expected_tunnels=2)
        self.verifyTunnelsUpCount(self.sp2, expected_tunnels=2)
        self.verifyTunnelsUpCount(self.sp3, expected_tunnels=4)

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

        src_seg_id = self.get_segment_id(segment=self.red_seg)
        dst_seg_id = self.get_segment_id(segment=self.blue_seg)
        src_seg = self.red_seg + " (" + str(src_seg_id) + ")"
        dst_seg = self.blue_seg + " (" + str(dst_seg_id) + ")"
        red_seg_def_zone_id = self.default_zone + " (" + str(
            self.get_zone_id_vrf(segment_name=self.red_seg, zone_name=self.default_zone)) + ")"
        blue_seg_def_zone_id = self.default_zone + " (" + str(
            self.get_zone_id_vrf(segment_name=self.blue_seg, zone_name=self.default_zone)) + ")"
        default_seg = self.default_seg + " (0)"

        sp1_tgw_tunnel = "to_{}_{}".format(self.sp1['name'], self.Catchall)
        sp3_tgw_tunnel = "to_{}_{}".format(self.sp3['name'], self.Catchall)
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_v6ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_v6ip3)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': "20001 (ACL: 1000)"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmpv6'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp3_tgw_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp3_tgw_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp3_tgw_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': red_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': blue_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': '20000'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': dst_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'DNAT Rule ID', 'value': '20000'}]
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_v6ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_v6ip3)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': "Enforce Overlay ({})".format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmpv6'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp1_tgw_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp1_tgw_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp1_tgw_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Allowed by peer'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': red_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': blue_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': dst_seg}]
        self.step.genStep("Verify that traffic flows after adding security policy")
        # time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst3, src_ip=self.flow_src_v6ip1,
                            dst_ip=self.flow_dst_v6ip3, ping=True, tcp_ports=[], udp_ports=[], ipv6_traffic=True)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_v6ip1, dst_ip=self.flow_dst_v6ip3, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_v6ip1, dst_ip=self.flow_dst_v6ip3, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))

        self.google_v6ip = self.extract_ipv6_from_ping_output(self.src_sess1)
        self.step.genInfo("Google IPv6 address extracted: {}".format(self.google_v6ip))
        sp1_pt_tunnel = "Passthrough_INET1v6_{}".format(self.Catchall)
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_v6ip1)},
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': red_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': default_seg},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Overlay Internet Policy',
             'value': 'Local breakout'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': default_seg}]

        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst3, src_ip=self.flow_src_v6ip1,
                            dst_ip="google.com", ping=True, tcp_ports=[], udp_ports=[], ipv6_traffic=True)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_v6ip1, dst_ip=self.google_v6ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def after(self):
        self.deleteIntersegment_DNAT(segment=self.red_seg)
        self.removeBIO()
        self.deleteHAgroup()
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_lan0,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=self.interfaces_lan2,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.deleteSecurityPolicy_vrf(policy='default', src_zone=self.default_seg, dst_zone=self.default_seg,
                                      src_segment=self.red_seg, dst_segment=self.default_seg)
        self.deleteSecurityPolicy_vrf(policy='default', src_zone=self.default_seg, dst_zone=self.default_seg,
                                      src_segment=self.red_seg, dst_segment=self.blue_seg)
        self.delete_vrrp(self.nepk1)
        self.delete_vrrp(self.nepk2)
