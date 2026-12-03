import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw,
    pytest.mark.test_tc06_vrf_aws_tgw_multi_tgws_diff_region_change_vti_pool_subnet
]
class TestVrfAwsTgwMultiTgwsDiffRegionChangeVtiPoolSubnet(SystemVxoaAwsTgwTemp, TestCase):
    """
    VXOA-74784: Testcase to associate two TGWs in different region change VTI pool subnet, tunnels should come up
    author: mchavda
    Category/group: aws_tgw
    Feature: AWS Transit Gateway group
    Supported version: 9.1.x
    Test steps:
    Pre-requisite: Two TGWs should be created on AWS. "transit-gateway-ohio-sqa" and "transit-gateway-California-sqa"
    are already created on AWS.
    1. Configure VTI Global Pool, BGP Global Pool - this is configured in setup testcase
    2. Configure interface labels in network manager
    3. Click on Network Manager Association TAB of AWS Network Manager and associate TGW.
        Associate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    4. Verify the TP tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    5. Verify tgw connection status Up
    6. Verify BGP session for TP vti tunnels
    7. Create and Apply Overlay
    8. Verify the SDWAN tunnels are up
    9. Change VTI pool subnet range from <redacted-ip> to <redacted-ip>
    10. Verify tgw connection status Up after renegotiation
    11. Verify BGP session for TP vti tunnels with new VTI pool subnet range
    12. Verify the TP tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    13. Verify the routes learned with route type EBPG, peer type PE and nexthop is VTI interface ip starts with 169.254.80
    14. Restore all other configs in the teardown
    15. Dissociate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    16. Verify the tunnels are deleted
    """

    def init(self):
        self.wan_labels_id = self.get_label_id()
        self.TGW_label_id = self.wan_labels_id[self.label_TGW]
        self.TGW2_label_id = self.wan_labels_id[self.label_TGW2]

    def test_tc06_vrf_aws_tgw_multi_tgws_diff_region_change_vti_pool_subnet(self):
        self.configure_tp_aws_interface_labels(interfaces_list=[self.TGW_label_id])
        if self.beyond9500:
            nepks = [self.nepk1, self.nepk2]
            tgw_ids = [[self.transit_gateway_california_sqa_id], [self.transit_gateway_ohio_sqa_id]]
            self.configure_tp_aws_tgw_association(nepks=nepks, tgws=tgw_ids)
        else:
            nm_association_data = {
                self.transit_gateway_california_sqa_id: [
                    self.nepk1
                ],
                self.transit_gateway_ohio_sqa_id: [
                    self.nepk2
                ]
            }
            self.configure_tp_aws_tgw_association_9_4_x(data=nm_association_data)
        time.sleep(60)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, conn=1)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, conn=1)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk1, self.TGW_label_id, count=2)
        self.verify_bgp_session_established(self.nepk2, self.TGW_label_id, count=2)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-California-sqa_TGW_Primary_1
        sp1_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_Primary_0".format(self.transit_gateway_california_sqa_name,
                                                                   self.label_TGW)
        sp1_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_Primary_1".format(self.transit_gateway_california_sqa_name,
                                                                   self.label_TGW)
        self.check_passthrough_tunnel_state(sp=self.sp1, tunnel=sp1_tgw_tunnel_0, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.check_passthrough_tunnel_state(sp=self.sp1, tunnel=sp1_tgw_tunnel_1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        # ThirdParty_AWS_transit-gateway-ohio-sqa_TGW_Primary_1
        sp2_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_Primary_0".format(self.transit_gateway_ohio_sqa_name, self.label_TGW)
        sp2_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_Primary_1".format(self.transit_gateway_ohio_sqa_name, self.label_TGW)
        self.check_passthrough_tunnel_state(sp=self.sp2, tunnel=sp2_tgw_tunnel_0, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.check_passthrough_tunnel_state(sp=self.sp2, tunnel=sp2_tgw_tunnel_1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')

        tp_service_name_list = self.get_all_tp_peername_passthrough_tunnels()
        self.add_services_name(tp_service_name_list)
        services_num = self.get_services_name(
            [self.transit_gateway_california_sqa_name, self.transit_gateway_ohio_sqa_name])
        BIOdetail = {'name': self.BIO_DefaultTGW,
                     'wanPorts': {"primary": [self.TGW_label_id], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": [services_num[0], services_num[1], "local_breakout"],
                                        "localBreakout": {"primary": [self.TGW_label_id], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_DefaultTGW\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.removeBIO()
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO_DefaultTGW)
        # Verify BIO tunnels count
        self.verify_tunnels_up_count(self.sp1, expected_tunnels=1)
        self.verify_tunnels_up_count(self.sp2, expected_tunnels=1)
        time.sleep(10)

        route_to_verify1 = [self.app_routes[1]]
        route_to_verify2 = [self.app_routes[0]]
        self.verify_sp_route(self.sp1, routes=route_to_verify1)
        self.verify_sp_route(self.sp2, routes=route_to_verify2)

        self.configure_tp_aws_vti_cidr(self.vti_subnet_pool_new, self.vti_subnet_mask)
        time.sleep(60)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, conn=1)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, conn=1)

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=2)

        # Verify BGP session for TP vti tunnels
        self.verify_bgp_session_established(self.nepk1, self.TGW_label_id, count=2)
        self.verify_bgp_session_established(self.nepk2, self.TGW_label_id, count=2)

        # Verify Third party labels pass through tunnels count
        # ThirdParty_AWS_transit-gateway-California-sqa_TGW_Primary_1
        sp1_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_Primary_0".format(self.transit_gateway_california_sqa_name,
                                                                   self.label_TGW)
        sp1_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_Primary_1".format(self.transit_gateway_california_sqa_name,
                                                                   self.label_TGW)
        self.check_passthrough_tunnel_state(sp=self.sp1, tunnel=sp1_tgw_tunnel_0, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.check_passthrough_tunnel_state(sp=self.sp1, tunnel=sp1_tgw_tunnel_1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        # ThirdParty_AWS_transit-gateway-ohio-sqa_TGW_Primary_1
        sp2_tgw_tunnel_0 = "ThirdParty_AWS_{}_{}_Primary_0".format(self.transit_gateway_ohio_sqa_name, self.label_TGW)
        sp2_tgw_tunnel_1 = "ThirdParty_AWS_{}_{}_Primary_1".format(self.transit_gateway_ohio_sqa_name, self.label_TGW)
        self.check_passthrough_tunnel_state(sp=self.sp2, tunnel=sp2_tgw_tunnel_0, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.check_passthrough_tunnel_state(sp=self.sp2, tunnel=sp2_tgw_tunnel_1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')

        self.verify_sp_route(self.sp1, routes=route_to_verify1, aws_vti_cidr="169.254.80")
        self.verify_sp_route(self.sp2, routes=route_to_verify2, aws_vti_cidr="169.254.80")

    def tearDown(self):
        self.configure_tp_aws_vti_cidr(self.vti_subnet_pool, self.vti_subnet_mask)
        self.add_services_name()
        self.removeBIO()
        if self.beyond9500:
            self.remove_tp_aws_tgw_association(nepks=[self.nepk1, self.nepk2])
        else:
            nm_association_data = {self.tgw_mumbai_id: [],
                                   self.transit_gateway_california_sqa_id: [],
                                   self.transit_gateway_ohio_sqa_id: []}
            self.configure_tp_aws_tgw_association_9_4_x(data=nm_association_data)
        self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=0)
