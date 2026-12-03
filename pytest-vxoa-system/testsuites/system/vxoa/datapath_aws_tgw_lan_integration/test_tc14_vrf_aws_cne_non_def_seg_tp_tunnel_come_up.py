import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *
pytestmark = [
    pytest.mark.system_test_vxoa_aws_cne_lan_int,
    pytest.mark.test_tc14_vrf_aws_cne_default_to_non_def_seg_tp_tunnels_come_up
]
class TestVrfAwsCneDefToNonDefSegTpTunnelsComeUp(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-79889: Testcase to verify changing the segment post CNE assoc renegotiates tunnels created in segment assoc tab
    Testcase: Test_14
    author: mchavda
    Category/group: aws_cne_cloud_wan_integration
    Feature: core network edge(CNE) cloud wan integration
    Supported version: 9.5.2 & above
    Test steps:
    Pre-requisite: Created one Global network "GlobalNW_US" and created a policy to associate different region edge
    locations and segments
    1. Enable subnet sharing for default VRF in Routes page for ECVA and ECVB appliance
    2. Enable Lan subnet sharing for default VRF in Routes page for ECVD and ECVE appliance
    3. Configure Segment & Zone association in ANM
    4. Click on Network Manager Association TAB of AWS Network Manager and associate CNEs.
        Associate Oregon and N Virginia CNEs with ECVD and ECVE respectively
    5. Verify VTI tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    6. Verify two BGP session established for network label configure in NM page
    7. Verify two Third-party tunnels are Up for each label configuration
    8. Verify two CNE connection status are Up
    9. Verify ping traffic between TGA to TGB
    10. Abort the ping traffic initiated from TGA
    11. Configure tunnels setting to ipsec for Voice label and check blue segment
    12. Update segement to blue for Lan0 interface on ECVA & ECVB
    13. Enable Lan subnet sharing for blue & default segments
    14. Configure segment & zone association on ANM to blue and Prod
    15. Verify step 5 to 9
    Tear down
    16. Dissociate CNEs with ECVD and ECVE
    17. Verify the tunnels are deleted
    18. Verify VTI tunnels are deleted and tunnel count should be zero
    19. Remove Segment and Zone association for Default & blue segments
    20. AWS tunnel setting reset to Default segment
    21. Update lan0 interface segment to Default on ECVA & ECVB
    22. Abort the ping traffic initiated from TGD
    """

    def init(self):
        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs = [self.blue_seg]
        self.zones = ["Default"]
        self.src_segment = self.blue_seg

    def test_tc14_vrf_aws_cne_non_def_seg_tp_tunnel_come_up(self):
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.default_seg)
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp3, self.sp4], vrf=self.default_seg, add_local_wan=False)

        aws_cne_segment = [self.default_seg]
        aws_tgw_rtb = [self.tgw_oreg_rtb, self.tgw_virg_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb=aws_tgw_rtb, aws_cne_segment=aws_cne_segment)

        self.cne_global_nw_west_2_id = "{0}/{1}/{2}".format(self.global_network_GlobalNW_US_id,
                                                            self.core_network_GlobalNW_US_id, self.region_us_west_2)
        self.cne_global_nw_east_1_id = "{0}/{1}/{2}".format(self.global_network_GlobalNW_US_id,
                                                            self.core_network_GlobalNW_US_id, self.region_us_east_1)
        nepks = [self.nepk3, self.nepk4]
        cne_ids = [[self.cne_global_nw_west_2_id], [self.cne_global_nw_east_1_id]]
        self.configure_tp_aws_tgw_association(nepks=nepks, cnes=cne_ids)
        time.sleep(60)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk3, self.voice_label_id, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk4, self.voice_label_id, tun_count=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk3, self.voice_label_id, count=2)
        self.verify_bgp_session_established(self.nepk4, self.voice_label_id, count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk3, conn=2)
        self.verify_tp_aws_tgw_connection_status(self.nepk4, conn=2)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-oregon-sqa_TGW_Primary_1
        sp3_cne_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.region_us_west_2,
                                                              self.label_Voice, self.default_seg)
        sp3_cne_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.region_us_west_2,
                                                              self.label_Voice, self.default_seg)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_1)

        # ThirdParty_AWS_transit-gateway-n-virginia-sqa_TGW_Primary_1
        sp4_cne_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.region_us_east_1, self.label_Voice,
                                                              self.default_seg)
        sp4_cne_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.region_us_east_1, self.label_Voice,
                                                              self.default_seg)
        self.verify_pt_third_party_tunnels(self.nepk4, pt_tunnel=sp4_cne_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk4, pt_tunnel=sp4_cne_tunnel_1)

        route_to_verify1 = self.cne_ecvb_leaned_routes
        self.verify_sp_route(self.sp3, routes=route_to_verify1)
        route_to_verify2 = self.cne_ecva_leaned_routes
        self.verify_sp_route(self.sp4, routes=route_to_verify2)

        time.sleep(180)
        self.step.genStep("Verify ping(icmp) traffic")
        "to_SQA-AUTO-AWS1-ECVD_DefaultLanTGW"
        ol_tunnel1 = "to_{}_{}".format(self.sp3['name'], self.BIO_DefaultLanTGW)
        ol_tunnel2 = "to_{}_{}".format(self.sp1['name'], self.BIO_DefaultLanTGW)
        ol_tunnel3 = "to_{}_{}".format(self.sp2['name'], self.BIO_DefaultLanTGW)
        ol_tunnel4 = "to_{}_{}".format(self.sp4['name'], self.BIO_DefaultLanTGW)
        sp3_cne_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.region_us_west_2, self.label_Voice,
                                                          self.default_seg)
        sp4_cne_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.region_us_east_1, self.label_Voice,
                                                          self.default_seg)

        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'}]
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO_DefaultLanTGW)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'}]
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'}]
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO_DefaultLanTGW)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel4},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel4},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel4},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'}]

        self.sendallTraffic(src_ssh_key=self.cal_pem_key, src=self.traffic_src1, src_ip=self.flow_src_ip1,
                            dst_ssh_key=self.ohi_pem_key, dst=self.traffic_dst1, dst_ip=self.flow_dst_ip1, ping=True)
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp4, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))
        self.abortTraffic(only_source=True)

        self.configure_tp_aws_tunnel_settings(self.label_Voice, segments=[self.blue_seg])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)

        # self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.blue_seg, add_local_wan=False)
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp3, self.sp4], vrf=self.default_seg, add_local_wan=False)

        aws_cne_segment = [self.cne_prod_seg]
        aws_tgw_rtb = [self.tgw_oreg_rtb, self.tgw_virg_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb=aws_tgw_rtb, aws_cne_segment=aws_cne_segment,
                                                           segment=self.blue_seg)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk3, self.voice_label_id, segment=self.blue_seg, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk4, self.voice_label_id, segment=self.blue_seg, tun_count=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk3, self.voice_label_id, segment=self.blue_seg, count=2)
        self.verify_bgp_session_established(self.nepk4, self.voice_label_id, segment=self.blue_seg, count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk3, segment=self.blue_seg, conn=2)
        self.verify_tp_aws_tgw_connection_status(self.nepk4, segment=self.blue_seg, conn=2)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-oregon-sqa_TGW_Primary_1
        sp3_cne_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.region_us_west_2,
                                                              self.label_Voice, self.blue_seg)
        sp3_cne_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.region_us_west_2,
                                                              self.label_Voice, self.blue_seg)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk3, pt_tunnel=sp3_cne_tunnel_1)

        # ThirdParty_AWS_transit-gateway-n-virginia-sqa_TGW_Primary_1
        sp4_cne_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.region_us_east_1, self.label_Voice,
                                                              self.blue_seg)
        sp4_cne_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.region_us_east_1, self.label_Voice,
                                                              self.blue_seg)
        self.verify_pt_third_party_tunnels(self.nepk4, pt_tunnel=sp4_cne_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk4, pt_tunnel=sp4_cne_tunnel_1)

        route_to_verify1 = [self.cne_ecvb_leaned_routes[1]]
        self.verify_sp_route(self.sp3, routes=route_to_verify1, segment=self.blue_seg)
        route_to_verify2 = [self.cne_ecva_leaned_routes[1]]
        self.verify_sp_route(self.sp4, routes=route_to_verify2, segment=self.blue_seg)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        seg_blue_id = self.src_segment + " (" + str(src_seg_id) + ")"

        time.sleep(180)
        self.step.genStep("Verify ping(icmp) traffic")
        "to_SQA-AUTO-AWS1-ECVD_DefaultLanTGW"
        ol_tunnel1 = "to_{}_{}".format(self.sp3['name'], self.BIO_DefaultLanTGW)
        ol_tunnel2 = "to_{}_{}".format(self.sp1['name'], self.BIO_DefaultLanTGW)
        ol_tunnel3 = "to_{}_{}".format(self.sp2['name'], self.BIO_DefaultLanTGW)
        ol_tunnel4 = "to_{}_{}".format(self.sp4['name'], self.BIO_DefaultLanTGW)
        sp3_cne_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.region_us_west_2, self.label_Voice,
                                                          self.blue_seg)
        sp4_cne_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.region_us_east_1, self.label_Voice,
                                                          self.blue_seg)

        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': seg_blue_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': seg_blue_id}]
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO_DefaultLanTGW)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': seg_blue_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': seg_blue_id}]
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': seg_blue_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': seg_blue_id}]
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO_DefaultLanTGW)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel4},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel4},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel4},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': seg_blue_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': seg_blue_id}]

        self.sendallTraffic(src_ssh_key=self.cal_pem_key, src=self.traffic_src1, src_ip=self.flow_src_ip1,
                            dst_ssh_key=self.ohi_pem_key, dst=self.traffic_dst1, dst_ip=self.flow_dst_ip1, ping=True)
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp4, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))
        assert_true(True)

    def tearDown(self):
        # self.removeBIO()
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.blue_seg, add_local_lan=False,
        #                                    add_local_wan=False)
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2, self.sp3, self.sp4], vrf=self.default_seg,
        #                                    add_local_lan=False, add_local_wan=False)
        self.remove_tp_aws_tgw_association(nepks=[self.nepk3, self.nepk4])
        self.verify_vti_cidr_subnets(self.nepk3, self.voice_label_id, segment=self.blue_seg, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk4, self.voice_label_id, segment=self.blue_seg, tun_count=0)
        time.sleep(180)
        self.delete_tp_aws_tgw_segment_zone_association()
        self.delete_tp_aws_tgw_segment_zone_association(segment=self.blue_seg)
        # self.delete_aws_resources()
        self.configure_tp_aws_tunnel_settings(self.label_Voice, segments=[self.default_seg])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces,
                                           vrfs=[self.default_seg], zones=self.zones)
        self.traffic_src_sess = self.tgs[0]['tgsess']
        self.abortTraffic(only_source=True)
