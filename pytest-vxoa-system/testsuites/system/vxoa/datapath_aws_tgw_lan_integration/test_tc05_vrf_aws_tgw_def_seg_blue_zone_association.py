import pytest
import time

from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw_lan_int,
    pytest.mark.test_tc05_vrf_aws_tgw_def_seg_blue_zone_association
]
class TestVrfAwsTgwDefSegBlueZoneAssociation(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-77702: Testcase to different zone different segment association, allow/deny of traffic in zones & verify traffic flows accordingly.
    Testcase: Test_18
    author: mchavda
    Category/group: aws_lan_tgw_ingeration
    Feature: AWS Lan Transit Gateway group
    Supported version: 9.5.2 & above
    Test steps:
    Pre-requisite: Two TGWs should be created on AWS. "transit-gateway-ohio-sqa" and "transit-gateway-California-sqa"
    are already created on AWS.
    1. Configure red and blue zone in Zones page
    2. Click on Network Manager Association TAB of AWS Network Manager and associate TGW.
        Associate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    3. Verify the Third-party tunnels are Up
    4. Verify the tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    5. Verify the BGP session established for network label configure in NM page
    6. Verify transit gateway connection status is Up
    7. Add security policy to allow the traffic between default zone and blue zone in default segements
    8. Verify the Ping traffic on ECVA, ECVB, ECVD & ECVF
    9. Update security policy to deny the traffic between default zone and blue zone in default segements
    10. Verify the Ping traffic drop on ECVD
    11. Add security policy to allow the traffic between default zone and blue zone in default segements
    12. Verify the Ping traffic on ECVA, ECVB, ECVD & ECVF
    13. Restore all other configs in the teardown
    14. Delete the security policy
    15. Dissociate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    16. Verify the tunnels are deleted
    17. Delete the Blue zone association in segment zone association page
    18. Update the tunnel setting to default zone
    19. Delete Red and Blue zone
    20. Configure default segement zone association
    21. Stop the traffic
    """

    def init(self):
        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]

    def test_tc05_vrf_aws_tgw_def_seg_blue_zone_association(self):
        self.add_zones(zones=[self.blue_zone, self.red_zone])

        nepks = [self.nepk1, self.nepk2]
        tgw_ids = [[self.transit_gateway_california_sqa_id], [self.transit_gateway_ohio_sqa_id]]
        self.configure_tp_aws_tgw_association(nepks=nepks, tgws=tgw_ids)
        time.sleep(60)

        aws_tgw_rtb = [self.tgw_cal_rtb, self.tgw_ohio_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb, segment=self.default_seg, zone=self.blue_zone)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-California-sqa_TGW_Primary_1
        sp1_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.transit_gateway_california_sqa_name,
                                                              self.label_Voice, self.default_seg)
        sp1_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.transit_gateway_california_sqa_name,
                                                              self.label_Voice, self.default_seg)
        # Verify ThirdParty tunnels count
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel=sp1_tgw_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel=sp1_tgw_tunnel_1)

        sp2_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.transit_gateway_ohio_sqa_name, self.label_Voice,
                                                              self.default_seg)
        sp2_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.transit_gateway_ohio_sqa_name, self.label_Voice,
                                                              self.default_seg)
        self.verify_pt_third_party_tunnels(self.nepk2, pt_tunnel=sp2_tgw_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk2, pt_tunnel=sp2_tgw_tunnel_1)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, segment=self.default_seg, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, segment=self.default_seg, tun_count=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk1, self.voice_label_id, segment=self.default_seg, count=2)
        self.verify_bgp_session_established(self.nepk2, self.voice_label_id, segment=self.default_seg, count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, segment=self.default_seg, conn=2)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, segment=self.default_seg, conn=2)

        self.addSecurityPolicy_vrf(src_zone=self.default_zone, dst_zone=self.blue_zone, src_segment=self.default_seg,
                                   dst_segment=self.default_seg, action="allow")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone=self.blue_zone, dst_zone=self.default_zone, src_segment=self.default_seg,
                                   dst_segment=self.default_seg, action="allow")

        self.step.genStep("Verify ping(icmp) traffic")
        ol_tunnel1 = "to_{}_{}".format(self.sp1['name'], self.BIO_DefaultLanTGW)
        ol_tunnel2 = "to_{}_{}".format(self.sp3['name'], self.BIO_DefaultLanTGW)
        ol_tunnel3 = "to_{}_{}".format(self.sp4['name'], self.BIO_DefaultLanTGW)
        ol_tunnel4 = "to_{}_{}".format(self.sp2['name'], self.BIO_DefaultLanTGW)
        sp1_tgw_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.transit_gateway_california_sqa_name, self.label_Voice,
                                                          self.default_seg)
        sp2_tgw_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.transit_gateway_ohio_sqa_name, self.label_Voice,
                                                          self.default_seg)
        self.default_seg_id = 0
        self.blue_zone_id = self.get_zone_id_vrf(segment_name=self.default_seg, zone_name=self.blue_zone)
        self.default_zone_id = self.get_zone_id_vrf(segment_name=self.default_seg, zone_name=self.default_zone)
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip4)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip4)},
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': "{} ({})".format(self.default_zone, self.default_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': "{} ({})".format(self.blue_zone, self.blue_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': "{} to {} ({}_{})".format(self.default_zone, self.blue_zone, self.default_zone_id, self.blue_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': '20000'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': "{} ({})".format(self.default_seg, self.default_seg_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': "{} ({})".format(self.default_seg, self.default_seg_id)}]
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip4)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip4)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO_DefaultLanTGW)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Allowed by peer'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': "{} ({})".format(self.default_zone, self.default_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': "{} ({})".format(self.blue_zone, self.blue_zone_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': "{} ({})".format(self.default_seg, self.default_seg_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': "{} ({})".format(self.default_seg, self.default_seg_id)}]

        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip4)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip4)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp2_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp2_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp2_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': "{} ({})".format(self.blue_zone, self.blue_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': "{} ({})".format(self.default_zone, self.default_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name',
             'value': "{} to {} ({}_{})".format(self.blue_zone, self.default_zone, self.blue_zone_id,
                                                self.default_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': '20000'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': "{} ({})".format(self.default_seg, self.default_seg_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': "{} ({})".format(self.default_seg, self.default_seg_id)}]
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip4)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip4)},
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Allowed by peer'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': "{} ({})".format(self.blue_zone, self.blue_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': "{} ({})".format(self.default_zone, self.default_zone_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': "{} ({})".format(self.default_seg, self.default_seg_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': "{} ({})".format(self.default_seg, self.default_seg_id)}]
        self.sendallTraffic(src_ssh_key=self.ore_pem_key, src=self.traffic_src2, src_ip=self.flow_src_ip4,
                            dst_ssh_key=self.vir_pem_key, dst=self.traffic_dst2, dst_ip=self.flow_dst_ip4, ping=True)

        time.sleep(60)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp4, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))
        self.abortTraffic(only_source=True)
        self.addSecurityPolicy_vrf(src_zone=self.default_zone, dst_zone=self.blue_zone, src_segment=self.default_seg,
                                   dst_segment=self.default_seg, action="deny")
        time.sleep(10)
        self.addSecurityPolicy_vrf(src_zone=self.blue_zone, dst_zone=self.default_zone, src_segment=self.default_seg,
                                   dst_segment=self.default_seg, action="deny")

        expected_flow_details_sp5 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': '{}'.format(self.flow_src_ip4)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': '{}'.format(self.flow_dst_ip4)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': ol_tunnel1},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Deny'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': "{} ({})".format(self.default_zone, self.default_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': "{} ({})".format(self.blue_zone, self.blue_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name',
             'value': "{} to {} ({}_{})".format(self.default_zone, self.blue_zone, self.default_zone_id,
                                                self.blue_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': '20000'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': "{} ({})".format(self.default_seg, self.default_seg_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': "{} ({})".format(self.default_seg, self.default_seg_id)}]

        self.sendallTraffic(src_ssh_key=self.ore_pem_key, src=self.traffic_src2, src_ip=self.flow_src_ip4,
                            dst_ssh_key=self.vir_pem_key, dst=self.traffic_dst2, dst_ip=self.flow_dst_ip4, ping=True)
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp5))
        self.abortTraffic(only_source=True)
        self.addSecurityPolicy_vrf(src_zone=self.default_zone, dst_zone=self.blue_zone, src_segment=self.default_seg,
                                   dst_segment=self.default_seg, action="allow")
        time.sleep(10)
        self.addSecurityPolicy_vrf(src_zone=self.blue_zone, dst_zone=self.default_zone, src_segment=self.default_seg,
                                   dst_segment=self.default_seg, action="allow")
        time.sleep(30)
        self.sendallTraffic(src_ssh_key=self.ore_pem_key, src=self.traffic_src2, src_ip=self.flow_src_ip4,
                            dst_ssh_key=self.vir_pem_key, dst=self.traffic_dst2, dst_ip=self.flow_dst_ip4, ping=True)
        time.sleep(60)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp4, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))

    def tearDown(self):
        policy_data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}},
                       "options": {"merge": False, "templateApply": False}}
        map = "0_0"
        tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
        postGmsRestSession(tail_url, policy_data)
        self.remove_tp_aws_tgw_association(nepks=[self.nepk1, self.nepk2])
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, tun_count=0)
        self.delete_tp_aws_tgw_segment_zone_association(segment=self.default_seg, zone=self.blue_zone)
        self.configure_tp_aws_tunnel_settings(self.label_Voice)
        self.delete_zones(zones=[self.blue_zone, self.red_zone])
        aws_tgw_rtb = [self.tgw_cal_rtb, self.tgw_ohio_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb)
        self.abortTraffic(only_source=True)
