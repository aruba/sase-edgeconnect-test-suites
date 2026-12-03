import pytest
import time

from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw_lan_int,
    pytest.mark.test_tc04_vrf_aws_tgw_non_def_seg_tp_tunnel_come_up
]
class TestVrfAwsTgwNonDefSegTpTunnelComeUp(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-77701: Testcase to verify changing the segment post TGW assoc renegotiates tunnels created in segment assoc tab
    Testcase: Test_14
    author: mchavda
    Category/group: aws_lan_tgw_ingeration
    Feature: AWS Lan Transit Gateway group
    Supported version: 9.5.2 & above
    Test steps:
    Pre-requisite: Two TGWs should be created on AWS. "transit-gateway-ohio-sqa" and "transit-gateway-California-sqa"
    are already created on AWS.
    1. Click on Network Manager Association TAB of AWS Network Manager and associate TGW.
        Associate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    2. Verify the Third-party tunnels are Up
    3. Verify the tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    4. Verify the BGP session established for network label configure in NM page
    5. Verify transit gateway connection status is Up
    6. Delete default segment zone association in ANM
    7. Configure AWS segment zone association with Blue segment
    8. Verify the Third-party tunnels are Up
    9. Verify the tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    10. Verify the BGP session established for network label configure in NM page
    11. Verify transit gateway connection status is Up
    12. Dissociate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    13. Remove AWS segment zone association with Blue segment
    14. Configure tunnel setting to default
    15. Configure AWS segment zone association with default segment
    16. Verify the tunnels are deleted on default and blue segement
    """

    def init(self):
        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]

    def test_tc04_vrf_aws_tgw_non_def_seg_tp_tunnel_come_up(self):
        nepks = [self.nepk1, self.nepk2]
        tgw_ids = [[self.transit_gateway_california_sqa_id], [self.transit_gateway_ohio_sqa_id]]
        self.configure_tp_aws_tgw_association(nepks=nepks, tgws=tgw_ids)
        time.sleep(60)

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
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, tun_count=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk1, self.voice_label_id, count=2)
        self.verify_bgp_session_established(self.nepk2, self.voice_label_id, count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, conn=2)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, conn=2)

        self.delete_tp_aws_tgw_segment_zone_association(segment=self.default_seg)
        self.configure_tp_aws_tunnel_settings(self.label_Voice, segments=[self.blue_seg])
        time.sleep(60)
        aws_tgw_rtb = [self.tgw_cal_rtb, self.tgw_ohio_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb, segment=self.blue_seg)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-California-sqa_TGW_Primary_1
        sp1_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.transit_gateway_california_sqa_name,
                                                              self.label_Voice, self.blue_seg)
        sp1_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.transit_gateway_california_sqa_name,
                                                              self.label_Voice, self.blue_seg)
        # Verify ThirdParty tunnels count
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel=sp1_tgw_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel=sp1_tgw_tunnel_1)

        sp2_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.transit_gateway_ohio_sqa_name, self.label_Voice,
                                                              self.blue_seg)
        sp2_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.transit_gateway_ohio_sqa_name, self.label_Voice,
                                                              self.blue_seg)
        self.verify_pt_third_party_tunnels(self.nepk2, pt_tunnel=sp2_tgw_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk2, pt_tunnel=sp2_tgw_tunnel_1)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, segment=self.blue_seg, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, segment=self.blue_seg, tun_count=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk1, self.voice_label_id, segment=self.blue_seg, count=2)
        self.verify_bgp_session_established(self.nepk2, self.voice_label_id, segment=self.blue_seg, count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, segment=self.blue_seg, conn=2)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, segment=self.blue_seg, conn=2)

    def tearDown(self):
        self.remove_tp_aws_tgw_association(nepks=[self.nepk1, self.nepk2])
        self.delete_tp_aws_tgw_segment_zone_association(segment=self.blue_seg)
        self.configure_tp_aws_tunnel_settings(self.label_Voice)
        aws_tgw_rtb = [self.tgw_cal_rtb, self.tgw_ohio_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb)
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, segment=self.blue_seg, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, segment=self.blue_seg, tun_count=0)
