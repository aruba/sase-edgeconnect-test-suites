import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from urllib.error import HTTPError


pytestmark = [
    pytest.mark.single_stack_ipv6_edge_HA,
    pytest.mark.test_tc09_only_ipv6_ha_behaviour_verify_when_fpp_configured
]
class TestOnlyIpv6HaBehaviourVerifyWhenFppConfigured(SystemVxoaIPv6HaSegmentationTemp, TestCase):
    """
    SPATMN-7873: Verify Edge HÀ behaviour with traffic when Firewall Protection Profile (FPP) is configured
    Testcase: TC_14
    author: mchavda
    Category/group: vxoa_vrf_single_stack_ipv6_edge_HA
    Feature: Single stack IPv6 Edge HA
    Supported version: 9.6.0 & above
    Test steps:
        1. Configure deployment page with red vrf on ECVA, label and firewall mode for all ECVA, ECVB, ECVC appliances.
        2. Create IPv6 HA group between ECVA and ECVB appliances.
        3. Configure VRRP on HA appliances and verify expected vrrp state on the ECVA and ECVB appliances.
        4. Configure Firewall Protection Profile on HA appliances.
        5. Create BIO catchall overlay with internet breakout policy and apply it on ECVA, ECVB, ECVC appliances.
        6. Verify expected Tunnels are up on all appliances.
        7. Verify expected passthrough tunnels on ECVA appliance.
        8. Verify inbound port forwarding rules on HA appliances.
        9. Verify built-in policies on HA appliances.
        10. Verify end to end traffic flow between TGB1->ECVB to ECVC->TGC3.
        11. Fetch google IPv6 address by pinging google.com from TGB1.
        12. Verify local internet breakout traffic from TGB1->ECVB->ECVA appliance.
        13. Cleanup the configuration.
    """

    def init(self):
        self.MPLS1v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][5]]
        self.INET1v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][6]]
        self.MPLS2v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][7]]
        self.INET2v6 = self.wan_labels_id[self.drive_data['all_wan_labels'][8]]
        self.interfaces_lan0 = [self.apply_vrf_interface1]
        self.interfaces_lan2 = [self.apply_vrf_interface2]
        self.vrfs_red = [self.red_seg]
        self.zones = [self.default_zone]

    def test_tc09_only_ipv6_ha_behaviour_verify_when_fpp_configured(self):
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_lan2,
                                           vrfs=self.vrfs_red, zones=self.zones)

        self.addSecurityPolicy_vrf(src_zone=self.default_zone, dst_zone=self.default_zone, src_segment=self.red_seg,
                                   dst_segment=self.default_seg, action="allow")
        time.sleep(30)
        self.addIntersegment_DNAT(src_segment=self.red_seg, dst_segment=self.default_seg,
                                  dst_ip=self.flow_dst_v6ip3 + "/128")
        time.sleep(60)

        self.createIpv6HAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], app1_lan_ha_ips=[],
                               app1_wan_ha_ips=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[])

        self.config_vrrp(self.nepk2, self.vrrp_data)
        self.config_vrrp(self.nepk1, self.vrrp_data)
        self.verify_vrrp_state(self.nepk2, expected_mode="master")
        self.verify_vrrp_state(self.nepk1, expected_mode="backup")

        self.add_protection_profile(self.nepk1, segment=self.red_seg, zone=self.default_zone)
        self.add_protection_profile(self.nepk2, segment=self.red_seg, zone=self.default_zone)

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
        # dst_seg_id = self.get_segment_id(segment=self.red_seg)
        src_seg = self.red_seg + " (" + str(src_seg_id) + ")"
        # dst_seg = self.red_seg + " (" + str(dst_seg_id) + ")"
        sp1_tgw_tunnel = "to_{}_{}".format(self.sp2['name'], self.Catchall)
        sp3_tgw_tunnel = "to_{}_{}".format(self.sp3['name'], self.Catchall)
        red_seg_def_zone_id = self.default_seg + " (" + str(
            self.get_zone_id_vrf(segment_name=self.red_seg, zone_name=self.default_zone)) + ")"
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_v6ip4)},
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': red_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'DNAT Rule ID', 'value': '20000'}]
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_v6ip4)},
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': red_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': 'Default (0)'}]
        self.step.genStep("Verify that traffic flows after adding security policy")
        self.sendallTraffic(src=self.traffic_src4, dst=self.traffic_dst3, src_ip=self.flow_src_v6ip4,
                            dst_ip=self.flow_dst_v6ip3, ping=True, tcp_ports=[], udp_ports=[], ipv6_traffic=True)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_v6ip4, dst_ip=self.flow_dst_v6ip3, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_v6ip4, dst_ip=self.flow_dst_v6ip3, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))

        self.google_v6ip = self.extract_ipv6_from_ping_output(self.src_sess1)
        self.step.genInfo("Google IPv6 address extracted: {}".format(self.google_v6ip))
        sp1_pt_tunnel = "Passthrough_INET1v6_{}".format(self.Catchall)
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_v6ip4)},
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan1.101'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'lan1.101',
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'fd00::a9fe:',
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': red_seg_def_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default (0)'},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Overlay Internet Policy',
             'value': 'Local breakout'}]
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': self.ha_v6_ip_5},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.google_v6ip)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': "65299"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmpv6'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': "Passthrough_INET1v6_ForHA"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "Passthrough_INET1v6_ForHA"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "Passthrough_INET1v6_ForHA",
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan1.101'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'wan1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan1.101'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow: ZBF Exempted Builtin Policy'}]
        self.sendallTraffic(src=self.traffic_src4, dst=self.traffic_dst3, src_ip=self.flow_src_v6ip4,
                            dst_ip="google.com", ping=True, tcp_ports=[], udp_ports=[], ipv6_traffic=True)
        time.sleep(30)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_v6ip4, dst_ip=self.google_v6ip, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))
        assert_true(self.verifyFlowDetail(src_ip=self.ha_v6_ip_5, dst_ip=self.google_v6ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))

    def after(self):
        self.delete_protection_profile(self.nepk1)
        self.delete_protection_profile(self.nepk2)
        self.removeBIO()
        self.deleteHAgroup()
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_lan2,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.deleteSecurityPolicy_vrf(policy='default', src_zone=self.default_zone, dst_zone=self.default_zone,
                                     src_segment=self.red_seg, dst_segment=self.default_seg)
        time.sleep(30)
        self.deleteIntersegment_DNAT(segment=self.red_seg)
        self.delete_vrrp(self.nepk1)
        self.delete_vrrp(self.nepk2)
