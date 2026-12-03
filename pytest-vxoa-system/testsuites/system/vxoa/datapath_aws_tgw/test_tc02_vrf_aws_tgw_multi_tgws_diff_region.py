import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw,
    pytest.mark.test_tc02_vrf_aws_tgw_multi_tgws_diff_region
]
class TestVrfAwsTgwMultiTgwsDiffRegion(SystemVxoaAwsTgwTemp, TestCase):
    """
    VXOA-74780: Testcase to associate two TGWs in different region
    Testcase: AWS_TGW_04
    author: mchavda
    Category/group: aws_tgw
    Feature: AWS Transit Gateway group
    Supported version: 9.1.x
    Test steps:
    Pre-requisite: Two TGWs should be created on AWS. "transit-gateway-ohio-sqa" and "transit-gateway-California-sqa"
    are already created on AWS.
    1. Configure VTI Global Pool, BGP Global Pool - this is configured in setup testcase
    2. Configure interface labels in network manager page
    3. Click on Network Manager Association TAB of AWS Network Manager and associate TGW.
        Associate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    4. Verify the tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    5. Verify transit gateway connection status is Up
    6. Verify the BGP session established for network label configure in NM page
    7. Verify the Third-party tunnels are Up
    8. Create and Apply Overlay
    9. Verify the SDWAN tunnels are up
    10. Verify the TCP, UDP and ICMP traffic
    11. Verify the routes learned  with route type EBPG, peer type PE and nexthop is VTI interface ip starts with 169.254
    12. Restore all other configs in the teardown
    13. Dissociate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    14. Verify the tunnels are deleted
    """

    def init(self):
        self.wan_labels_id = self.get_label_id()
        self.TGW_label_id = self.wan_labels_id[self.label_TGW]
        self.TGW2_label_id = self.wan_labels_id[self.label_TGW2]

    def test_tc02_vrf_aws_tgw_multi_tgws_diff_region(self):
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

        # Verify VTI cidr tunnels count
        self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=2)
        self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=2)

        # Verify tgw connection status count
        self.verify_tp_aws_tgw_connection_status(self.nepk1, conn=1)
        self.verify_tp_aws_tgw_connection_status(self.nepk2, conn=1)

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

        sp1_tgw_tunnel = "ThirdParty_AWS_{}_{}_Primary".format(self.transit_gateway_california_sqa_name, self.label_TGW)
        sp2_tgw_tunnel = "ThirdParty_AWS_{}_{}_Primary".format(self.transit_gateway_ohio_sqa_name, self.label_TGW)
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp1_tgw_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp1_tgw_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp1_tgw_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Overlay Internet Policy',
             'value': self.overlay_internet_policy}]
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp2_tgw_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp2_tgw_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp2_tgw_tunnel, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Overlay Internet Policy', 'value':
                self.overlay_internet_policy}]
        self.step.genStep("Verify ping(icmp) traffic flows must take TP tunnels")
        self.sendallTraffic(src_ssh_key=self.sqa3_ecva_key, dst_ssh_key=self.sqa3_ecvb_key, src=self.traffic_src1,
                            dst=self.traffic_dst1, src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, ping=True,
                            tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        self.abortTraffic()
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'tcp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Overlay Internet Policy',
             'value': self.overlay_internet_policy}]
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'tcp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp2_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp2_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp2_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Overlay Internet Policy', 'value':
                self.overlay_internet_policy}]
        self.tgs = createSpecificTgInfos([self.traffic_src1], 'full', ssh_private_key=self.sqa3_ecva_key)
        self.tgs.append(createSpecificTgInfos([self.traffic_dst1], 'full', ssh_private_key=self.sqa3_ecvb_key)[0])
        self.step.genStep("Verify TCP traffic flows must take TP tunnels")
        self.sendTraffic(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, traffic_type='tcp')
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=80,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3,
                                          end_time='5m'))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=80,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4,
                                          end_time='5m'))
        self.abortTraffic(traffic_type='tcp')
        # self.abortTraffic()
        expected_flow_details_sp5 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': self.flow_detail[3]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'udp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'None',
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp1_tgw_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Overlay Internet Policy',
             'value': self.overlay_internet_policy}]
        expected_flow_details_sp6 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.flow_src_ip1)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.flow_dst_ip1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'udp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp2_tgw_tunnel,
             'verify_substring': True},
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Internet flow', 'value': 'Yes'}]
        self.sendallTraffic(src_ssh_key=self.sqa3_ecva_key, dst_ssh_key=self.sqa3_ecvb_key, src=self.traffic_src1,
                            dst=self.traffic_dst1, src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, ping=False,
                            src_type='tg', dst_type='tg', udp_ports=[81], udp_traffic_duration=20)
        self.tgs = createSpecificTgInfos([self.traffic_src1], 'full', ssh_private_key=self.sqa3_ecva_key)
        self.tgs.append(createSpecificTgInfos([self.traffic_dst1], 'full', ssh_private_key=self.sqa3_ecvb_key)[0])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=81,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp5,
                                          end_time='5m'))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=81,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp6,
                                          end_time='5m'))
        self.abortTraffic(traffic_type='udp')

        route_to_verify1 = [self.app_routes[1]]
        route_to_verify2 = [self.app_routes[0]]
        self.verify_sp_route(self.sp1, routes=route_to_verify1)
        self.verify_sp_route(self.sp2, routes=route_to_verify2)

    def tearDown(self):
        self.add_services_name()
        self.removeBIO()
        self.abortTraffic(traffic_type='tcp')
        self.abortTraffic(traffic_type='udp')
        self.abortTraffic()
        if self.beyond9500:
            self.remove_tp_aws_tgw_association(nepks=[self.nepk1, self.nepk2])
        else:
            nm_association_data = {self.tgw_mumbai_id: [],
                                   self.transit_gateway_california_sqa_id: [],
                                   self.transit_gateway_ohio_sqa_id: []}
            self.configure_tp_aws_tgw_association_9_4_x(data=nm_association_data)
        self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=0)
