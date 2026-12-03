import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *
pytestmark = [
    pytest.mark.system_test_vxoa_aws_cne_lan_int,
    pytest.mark.test_aa_vrf_aws_cne_cloud_wan_integration_setup
]
class TestVrfAwsTgwLanIntegrationSetup(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-77697: Testcase to setup AWS CNE cloud wan integration configuration
    Testcase: Test_01
    author: mchavda
    Category/group: aws_cne_cloud_wan_integration
    Feature: core network edge(CNE) cloud wan integration
    Supported version: 9.5.2 & above
    Test steps:
    1. Add red and blue segment
    2. Enable subnet sharing for non default segments
    3. Add new label with name "INET3"
    4. Update internal subnets with default values
    5. Update deployment profile to their initial config for both appliances ECVA and EVB
    6. Enable NAT flag for wan interface on ECVA, ECVB, ECVC and ECVD appliances
    7. Configure AWS subscriptions(provide access key and secret key)
    8. Verify the AWS reachability is successful or not
    9. Configure AWS interface Lan label "Voice" in ANM(AWS Network Manager)
    10. Update all appliance deployment profile with AWS interface labels
    11. Configure and apply the BIO to ECVA, ECVB, ECVD & ECVE
    12. Verify expected tunnels are UP
    13. Configure tunnels setting to ipsec for Voice label
    14. Configure VTI subnet pool with vti cidr (for aws range start with <redacted-ip>/24)
    15. Configure BGP asn global pool (reserved - 65412) and (range 64571 - 64580)
    16. Verify BGP asn global pool value
    17. Configure segment and zone association with california and ohio route table
    18. Configure AWS resources for all region of the appliances
    19. Configure BGP default route map to allow
    """

    def init(self):
        self.interfaces_sp1 = [self.dep_interfaces[0], self.dep_interfaces[1], self.dep_interfaces[2],
                               self.dep_interfaces[3], self.dep_interfaces[4], self.dep_interfaces[5]]
        self.interfaces_sp2 = [self.dep_interfaces[0], self.dep_interfaces[1], self.dep_interfaces[2],
                               self.dep_interfaces[3], self.dep_interfaces[4], self.dep_interfaces[5]]
        self.interfaces_sp3 = [self.dep_interfaces[0], self.dep_interfaces[3]]
        self.interfaces_sp4 = [self.dep_interfaces[0], self.dep_interfaces[3]]
        self.ecva_labels = [self.label_MPLS1, self.label_INET1, self.dep_labels[3], self.label_Voice,
                            self.dep_labels[3], self.dep_labels[3]]
        self.ecvb_labels = [self.label_MPLS2, self.label_INET2, self.dep_labels[3], self.label_Voice,
                            self.dep_labels[3], self.dep_labels[3]]
        self.ecvd_labels = [self.label_INET1, self.label_Voice]
        self.ecve_labels = [self.label_INET2, self.label_Voice]
        self.ecva_fwmodes = [self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[3], self.dep_fwmodes[3],
                             self.dep_fwmodes[3], self.dep_fwmodes[3]]
        self.ecvb_fwmodes = [self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[3], self.dep_fwmodes[3],
                             self.dep_fwmodes[3], self.dep_fwmodes[3]]
        self.ecvd_fwmodes = [self.dep_fwmodes[0], self.dep_fwmodes[3]]
        self.ecve_fwmodes = [self.dep_fwmodes[0], self.dep_fwmodes[3]]

    def test_aa_vrf_aws_cne_cloud_wan_integration_setup(self):
        self.add_segments()
        time.sleep(60)
        self.enableSubnetSharing_vrf(self.sps)

        # Test case starts from here
        self.add_label(wan_label={"8": {"name": "INET3", "active": True, "topology": 0}})
        self.modify_internal_subnets(subnet_to_add=[self.internal_subnets[0]])
        self.update_deployment_profile_vrf(self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.enable_nat_flag_under_deployment(self.sp1, nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.enable_nat_flag_under_deployment(self.sp2, nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.enable_nat_flag_under_deployment(self.sp3, nat1=self.auto_nat)
        self.enable_nat_flag_under_deployment(self.sp4, nat1=self.auto_nat)

        # Assigned public ip to LAN interface connecting to TGW
        # ECVA and ECVB both appliances assigned public ip to lan0 interfaces

        self.add_tp_aws_subscription(access_key=self.access_key, secret_key=self.secret_key)
        self.verify_tp_aws_subscription()

        self.lan_labels_id = self.get_label_id(int_type="lan")
        self.voice_label_id = self.lan_labels_id[self.label_Voice]
        self.configure_tp_aws_interface_labels(interfaces_list=[self.voice_label_id])

        self.update_deployment_profile(sp=self.sp1, all_update=False, label_update=True, fwmode_update=True,
                                       interfaces=self.interfaces_sp1, fwmodes=self.ecva_fwmodes,
                                       labels=self.ecva_labels)
        self.update_deployment_profile(sp=self.sp2, all_update=False, label_update=True, fwmode_update=True,
                                       interfaces=self.interfaces_sp2, fwmodes=self.ecvb_fwmodes,
                                       labels=self.ecvb_labels)
        self.update_deployment_profile(sp=self.sp3, all_update=False, label_update=True, fwmode_update=True,
                                       interfaces=self.interfaces_sp3, fwmodes=self.ecvd_fwmodes,
                                       labels=self.ecvd_labels)
        self.update_deployment_profile(sp=self.sp4, all_update=False, label_update=True, fwmode_update=True,
                                       interfaces=self.interfaces_sp4, fwmodes=self.ecve_fwmodes,
                                       labels=self.ecve_labels)
        self.wan_labels_id = self.get_label_id()
        self.INET1_label_id = self.wan_labels_id[self.label_INET1]
        self.INET2_label_id = self.wan_labels_id[self.label_INET2]
        BIOdetail = {'name': self.BIO_DefaultLanTGW,
                     'wanPorts': {"primary": [self.INET1_label_id, self.INET2_label_id], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                        "localBreakout": {"primary": [self.INET1_label_id], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_DefaultLanTGW\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO_DefaultLanTGW, sps=[self.sp1, self.sp2, self.sp3, self.sp4])
        self.verify_tunnels_up_count(self.sp1, expected_tunnels=1)
        self.verify_tunnels_up_count(self.sp2, expected_tunnels=1)
        self.verify_tunnels_up_count(self.sp3, expected_tunnels=1)
        self.verify_tunnels_up_count(self.sp4, expected_tunnels=1)

        self.configure_tp_aws_tunnel_settings(self.label_Voice)
        self.configure_tp_aws_vti_cidr(self.vti_subnet_pool, self.vti_subnet_mask)
        self.configure_tp_aws_tgw_bgp_asn_global_pool(start_range=self.bgp_global_asn_start_range,
                                                      end_range=self.bgp_global_asn_end_range)
        global_ans_pool = self.get_tp_aws_tgw_bgp_asn_global_pool()
        assert_true(global_ans_pool['startRange'] == self.bgp_global_asn_start_range)
        assert_true(global_ans_pool['endRange'] == self.bgp_global_asn_end_range)

        self.refresh_gms_job_13()
        time.sleep(100)
        self.refresh_gms_job_13()
        self.configure_aws_resources(rule_name=self.resource_rule_name_1, nepk=self.nepk1, sp=self.sp1,
                                     region=self.region_us_west_1, vpc=self.aws_vpc_1, route_table=self.aws_rt_1)
        self.configure_aws_resources(rule_name=self.resource_rule_name_2, nepk=self.nepk2, sp=self.sp2,
                                     region=self.region_us_east_2, vpc=self.aws_vpc_1, route_table=self.aws_rt_1)
        self.configure_aws_resources(rule_name=self.resource_rule_name_3, nepk=self.nepk3, sp=self.sp3,
                                     region=self.region_us_west_2, vpc=self.aws_vpc_1, route_table=self.aws_rt_1)
        self.configure_aws_resources(rule_name=self.resource_rule_name_4, nepk=self.nepk4, sp=self.sp4,
                                     region=self.region_us_east_1, vpc=self.aws_vpc_1, route_table=self.aws_rt_1)

        self.configure_default_rtmap_to_subsh(self.sp1, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_allow)
        self.configure_default_rtmap_to_subsh(self.sp2, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_allow)
        self.configure_default_rtmap_to_subsh(self.sp3, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_allow)
        self.configure_default_rtmap_to_subsh(self.sp4, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_allow)
