import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *
pytestmark = [
    pytest.mark.system_test_vxoa_aws_cne_lan_int,
    pytest.mark.test_tc18_vrf_aws_cne_lan_int_multi_tgws_diff_region,
    pytest.mark.skip(reason="Testbed limitation")
]
class TestVrfAwsTgwMultiCnesDiffRegion(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-80182: Testcase to associate two TGWs in different region and verify IPSec tunnels and traffic
    Testcase: Test_11
    Disabled: Testbed limitation - Initiate traffic from different region like Virginia to(TP tunnel) ECVD(Oregon) to(BIO tunnel) ECVA(California) to TGA
    author: mchavda
    Category/group: aws_cne_cloud_wan_integration
    Feature: core network edge(CNE) cloud wan integration
    Supported version: 9.5.2 & above
    Test steps:
    Pre-requisite: Two TGWs should be created on AWS. "transit-gateway-ohio-sqa" and "transit-gateway-California-sqa"
    are already created on AWS.
    1. Configure default route map to allow for ECVA & ACVB
    2. Click on Network Manager Association TAB of AWS Network Manager and associate TGW.
        Associate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    3. Verify the tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    4. Verify transit gateway connection status is Up
    5. Verify the BGP session established for network label configure in NM page
    6. Verify the Third-party tunnels are Up
    7. Verify the ICMP traffic
    8. Restore all other configs in the teardown
    9. Dissociate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    10. Verify the tunnels are deleted
    """

    def init(self):
        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]

    def test_tc18_vrf_aws_cne_lan_int_multi_tgws_diff_region(self):

        aws_cne_segment = [self.default_seg]
        aws_tgw_rtb = [self.tgw_oreg_rtb, self.tgw_virg_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb=aws_tgw_rtb, aws_cne_segment=aws_cne_segment)

        self.cne_global_nw_west_2_id = "{0}/{1}/{2}".format(self.global_network_GlobalNW_Europe_id,
                                                            self.core_network_GlobalNW_Europe_id, self.region_us_west_2)
        self.cne_global_nw_east_1_id = "{0}/{1}/{2}".format(self.global_network_GlobalNW_Europe_id,
                                                            self.core_network_GlobalNW_Europe_id, self.region_us_east_1)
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
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': self.flow_detail[3]},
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
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'Enforce Overlay ({})'.format(self.BIO_DefaultLanTGW)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp3_cne_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp3_cne_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp3_cne_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'}]
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp4_cne_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp4_cne_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp4_cne_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'}]
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'Enforce Overlay ({})'.format(self.BIO_DefaultLanTGW)},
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
        assert_true(True)

    def tearDown(self):
        self.remove_tp_aws_tgw_association(nepks=[self.nepk3, self.nepk4])
        self.verify_vti_cidr_subnets(self.nepk3, self.voice_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk4, self.voice_label_id, tun_count=0)
        time.sleep(30)
        self.delete_tp_aws_tgw_segment_zone_association()
        self.traffic_src_sess = self.tgs[0]['tgsess']
        self.abortTraffic(only_source=True)
