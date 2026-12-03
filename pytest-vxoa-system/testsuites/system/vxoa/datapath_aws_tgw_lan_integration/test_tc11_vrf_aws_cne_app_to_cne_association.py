import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *
pytestmark = [
    pytest.mark.system_test_vxoa_aws_cne_lan_int,
    pytest.mark.test_tc11_vrf_aws_cne_lan_int_app_to_cne_association
]
class TestVrfAwsCneIntAppToCneAssociation(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-79887: Testcase to associate CNE with the appliances and verify TP tunnels and traffic
    Testcase: Test_02,Test_13
    author: mchavda
    Category/group: aws_cne_cloud_wan_integration
    Feature: core network edge(CNE) cloud wan integration
    Supported version: 9.5.2 & above
    Test steps:
    Pre-requisite: Created one Global network "GlobalNW_US" and created a policy to associate different region edge
    locations and segments
    1. Enable Lan subnet sharing for default VRF in Routes page for ECVD and ECVE appliance
    2. Configure Segment & Zone association in ANM
    3. Click on Network Manager Association TAB of AWS Network Manager and associate CNEs.
        Associate Oregon and N Virginia CNEs with ECVD and ECVE respectively
    4. Verify VTI tunnels and Orchestration. For each link there will be 2 VTIs which gets created.
    5. Verify two BGP session established for network label configure in NM page
    6. Verify two Third-party tunnels are Up for each label configuration
    7. Verify two CNE connection status are Up
    8. Verify ping traffic between TGD to TGE
    Tear down
    9. Disabled Lan & Wan subnet sharing for default VRF in Routes page for ECVD and ECVE appliance
    10. Dissociate CNEs with ECVD and ECVE
    11. Verify the tunnels are deleted
    12. Verify VTI tunnels are deleted and tunnel count should be zero
    13. Remove Segment and Zone association
    14. Abort the ping traffic initiated from TGD
    """
    def init(self):
        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]

    def test_tc11_vrf_aws_cne_lan_int_app_to_cne_association(self):
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp3, self.sp4], vrf=self.default_seg, add_local_wan=False)
        aws_cne_segment = [self.default_seg]
        aws_tgw_rtb = [self.tgw_oreg_rtb, self.tgw_virg_rtb]
        self.configure_tp_aws_tgw_segment_zone_association(aws_tgw_rtb=aws_tgw_rtb, aws_cne_segment=aws_cne_segment)

        # self.configure_aws_resources(rule_name=self.resource_rule_name_3, nepk=self.nepk3, sp=self.sp3,
        #                              region=self.region_us_west_2, vpc=self.aws_vpc_1, route_table=self.aws_rt_1)
        # self.configure_aws_resources(rule_name=self.resource_rule_name_4, nepk=self.nepk4, sp=self.sp4,
        #                              region=self.region_us_east_1, vpc=self.aws_vpc_1, route_table=self.aws_rt_1)

        # self.configure_default_rtmap_to_subsh(self.sp3, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
        #                                       self.set_action_allow)
        # self.configure_default_rtmap_to_subsh(self.sp4, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
        #                                       self.set_action_allow)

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

        # Verify cne connection status count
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

        self.step.genStep("Verify ping(icmp) traffic")

        sp3_cne_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.region_us_west_2, self.label_Voice,
                                                          self.default_seg)
        sp4_cne_tunnel = "ThirdParty_AWS_{}_{}_{}".format(self.region_us_east_1, self.label_Voice,
                                                          self.default_seg)
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.tgd1_eth1_ip)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.tge1_eth1_ip)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': sp3_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "lan0"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'}]
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': '{}'.format(self.tgd1_eth1_ip)},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP',
             'value': '{}'.format(self.tge1_eth1_ip)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO_DefaultLanTGW},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': "pass-through-unshaped"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "pass-through-unshaped"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Rx Action', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN Tx Action', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': "pass-through-unshaped (lan0)"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': sp4_cne_tunnel,
             'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'}]

        self.sendallTraffic(src_ssh_key=self.ore_pem_key, src=self.traffic_src2, dst_ssh_key=self.vir_pem_key,
                            dst=self.traffic_dst2, src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, ping=True)
        time.sleep(20)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip4, dst_ip=self.flow_dst_ip4, sp=self.sp4, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))

    def tearDown(self):
        # self.enable_subnet_sharing_per_vrf(sps=[self.sp3, self.sp4], vrf=self.default_seg, add_local_lan=False,
        #                                    add_local_wan=False)
        self.remove_tp_aws_tgw_association(nepks=[self.nepk3, self.nepk4])
        self.verify_vti_cidr_subnets(self.nepk3, self.voice_label_id, tun_count=0)
        self.verify_vti_cidr_subnets(self.nepk4, self.voice_label_id, tun_count=0)
        time.sleep(30)
        self.delete_tp_aws_tgw_segment_zone_association()
        # self.delete_aws_resources()
        self.traffic_src_sess = self.tgs[0]['tgsess']
        self.abortTraffic(only_source=True)
