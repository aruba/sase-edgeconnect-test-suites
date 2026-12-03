import pytest
import time

from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw_lan_int,
    pytest.mark.test_tc03_vrf_aws_tgw_veirfy_learned_routes
]
class TestVrfAwsTgwVerifyLearnedRoutes(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-77700: Testcase to verify learned routes to be populated for TGW.
    Testcase: Test_13
    author: mchavda
    Category/group: aws_tgw
    Feature: AWS Transit Gateway group
    Supported version: 9.1.x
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
    7. Verify the routes learned  with route type EBPG, peer type PE and nexthop is VTI interface ip starts with 169.254
    8. Restore all other configs in the teardown
    9. Dissociate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    10. Verify the tunnels are deleted
    """

    def init(self):
        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]

    def test_tc03_vrf_aws_tgw_veirfy_learned_routes(self):
        self.configure_default_rtmap_to_subsh(self.sp2, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_allow)
        nepks = [self.nepk1, self.nepk2]
        tgw_ids = [[self.transit_gateway_california_sqa_id], [self.transit_gateway_ohio_sqa_id]]
        self.configure_tp_aws_tgw_association(nepks=nepks, tgws=tgw_ids)
        time.sleep(60)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, tun_count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, conn=2)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, conn=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk1, self.voice_label_id, count=2)
        self.verify_bgp_session_established(self.nepk2, self.voice_label_id, count=2)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-California-sqa_TGW_Primary_1
        sp1_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.transit_gateway_california_sqa_name,
                                                              self.label_Voice, self.default_seg)
        sp1_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.transit_gateway_california_sqa_name,
                                                              self.label_Voice, self.default_seg)
        # Verify ThirdParty tunnels count
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel=sp1_tgw_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk1, pt_tunnel=sp1_tgw_tunnel_1)

        # ThirdParty_AWS_transit-gateway-ohio-sqa_TGW_Primary_1
        sp2_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_{}_0".format(self.transit_gateway_ohio_sqa_name, self.label_Voice,
                                                              self.default_seg)
        sp2_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_{}_1".format(self.transit_gateway_ohio_sqa_name, self.label_Voice,
                                                              self.default_seg)
        self.verify_pt_third_party_tunnels(self.nepk2, pt_tunnel=sp2_tgw_tunnel_0)
        self.verify_pt_third_party_tunnels(self.nepk2, pt_tunnel=sp2_tgw_tunnel_1)

        route_to_verify1 = [self.app_routes[1], self.app_routes[3]]
        self.verify_sp_route(self.sp1, routes=route_to_verify1)
        route_to_verify2 = [self.app_routes[0], self.app_routes[2]]
        self.verify_sp_route(self.sp2, routes=route_to_verify2)

    def tearDown(self):
        self.remove_tp_aws_tgw_association(nepks=[self.nepk1, self.nepk2])
        self.verify_vti_cidr_subnets(self.nepk1, self.voice_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk2, self.voice_label_id, tun_count=0)
