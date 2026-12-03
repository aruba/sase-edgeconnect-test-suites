import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw,
    pytest.mark.test_aa_vrf_aws_tgw_setup
]
class TestVrfAwsTgwSetup(SystemVxoaAwsTgwTemp, TestCase):
    """
    VXOA-74778: Testcase to setup AWS tgw configuration
    Testcase: AWS_TGW_01
    author: mchavda
    Category/group: aws_tgw
    Feature: AWS Transit Gateway group
    Supported version: 9.1.x
    Test steps:
    1. Add red and blue segment
    2. Enable subnet sharing for non default segments
    3. Add new label with name "INET3"
    4. Update deployment profile to their initial config for both appliances ECVA and EVB
    5. Enable NAT flag for wan interface on both appliances
    6. Configure AWS subscriptions(provide access key and secret key)
    7. Verify the AWS reachability is successful or not
    8. Configure new labels "TGW" and "TGW2"
    9. Configure AWS interface labels
    10. Update deployment profile with AWS interface labels
    11. Configure and apply the BIO
    12. Verify expected tunnels are UP
    13. Configure VTI subnet pool with vti cidr (for aws range start with <redacted-ip>/16)
    14. Configure BGP asn global pool (reserved - 65412) and (range 64571 - 64580)
    15. Verify BGP asn global pool value
    """
    def test_aa_vrf_aws_tgw_setup(self):
        self.add_segments()
        time.sleep(60)
        self.enableSubnetSharing_vrf(self.sps)
        # Test case starts from here
        self.add_label(wan_label={"8": {"name": "INET3", "active": True, "topology": 0}})
        self.modify_internal_subnets(subnet_to_remove=[self.internal_subnets[0]])
        self.update_deployment_profile_vrf(self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.enable_nat_flag_under_deployment(self.sp1, nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.enable_nat_flag_under_deployment(self.sp2, nat1=self.auto_nat, nat2=self.auto_nat, nat3=self.auto_nat)
        self.add_tp_aws_subscription(access_key=self.access_key, secret_key=self.secret_key)
        self.verify_tp_aws_subscription()
        self.refresh_gms_job_13()
        time.sleep(100)
        self.refresh_gms_job_13()

        data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0},
                        "2": {"name": "INET1", "active": True, "topology": 0},
                        "3": {"name": "LTE", "active": True, "topology": 2},
                        "6": {"name": "INET2", "active": True, "topology": 0},
                        "7": {"name": "MPLS2", "active": True, "topology": 0},
                        "8": {"name": "INET3", "active": True, "topology": 0},
                        "9": {"name": "TGW", "active": True, "topology": 0},
                        "10": {"name": "TGW2", "active": True, "topology": 0}},
                "lan": {"4": {"name": "Voice", "active": True, "topology": 0},
                        "5": {"name": "Data", "active": True, "topology": 0}}}
        self.set_label(data=data)
        time.sleep(100)
        self.wan_labels_id = self.get_label_id()
        self.TGW_label_id= self.wan_labels_id[self.label_TGW]
        self.TGW2_label_id = self.wan_labels_id[self.label_TGW2]

        self.configure_tp_aws_interface_labels(interfaces_list=[self.TGW_label_id])
        self.update_deployment_profile(sp=self.sp1, all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0], self.dep_interfaces[1],
                                                   self.dep_interfaces[2]],
                                       labels=[self.label_TGW, self.label_TGW2, self.label_INET1])
        self.update_deployment_profile(sp=self.sp2, all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0], self.dep_interfaces[1],
                                                   self.dep_interfaces[2]],
                                       labels=[self.label_TGW, self.label_TGW2, self.label_INET1])

        BIOdetail = {'name': self.BIO_DefaultTGW,
                     'wanPorts': {"primary": [self.TGW_label_id], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout"],
                                        "localBreakout": {"primary": [self.TGW_label_id], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_DefaultTGW\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO_DefaultTGW)
        self.verify_tunnels_up_count(self.sp1, expected_tunnels=1)
        self.verify_tunnels_up_count(self.sp2, expected_tunnels=1)
        self.configure_tp_aws_tunnel_settings(label=self.label_TGW)
        self.configure_tp_aws_vti_cidr(self.vti_subnet_pool, self.vti_subnet_mask)
        self.configure_tp_aws_tgw_bgp_asn_global_pool(start_range=self.bgp_global_asn_start_range,
                                                      end_range=self.bgp_global_asn_end_range)
        global_ans_pool = self.get_tp_aws_tgw_bgp_asn_global_pool()
        assert_true(global_ans_pool['startRange'] == self.bgp_global_asn_start_range)
        assert_true(global_ans_pool['endRange'] == self.bgp_global_asn_end_range)

        # below steps covered in tc01
        # nm_association_data = {self.tgw_mumbai_id: [self.nepk1, self.nepk2]}
        # self.configure_tp_aws_tgw_association(data=nm_association_data)
        #
        # self.verify_vti_cidr_subnets(self.nepk1, self.TGW_label_id, tun_count=2)
        # self.verify_vti_cidr_subnets(self.nepk1, self.TGW2_label_id, tun_count=2)
        # self.verify_vti_cidr_subnets(self.nepk2, self.TGW_label_id, tun_count=2)
        # self.verify_vti_cidr_subnets(self.nepk2, self.TGW2_label_id, tun_count=2)
