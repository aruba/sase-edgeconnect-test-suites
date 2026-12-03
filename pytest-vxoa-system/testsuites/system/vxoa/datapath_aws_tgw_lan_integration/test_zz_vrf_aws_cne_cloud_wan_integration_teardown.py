import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *
pytestmark = [
    pytest.mark.system_test_vxoa_aws_cne_lan_int,
    pytest.mark.test_zz_vrf_aws_cne_cloud_wan_integration_teardown,
]
class TestVrfAwsTgwLanIntegrationTeardown(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-77704: Testcase to clean up AWS CNE cloud wan integration configuration
    Testcase: Test_01, Test_47
    author: mchavda
    Category/group: aws_cne_cloud_wan_integration
    Feature: core network edge(CNE) cloud wan integration
    Supported version: 9.5.2 & above
    Test steps:
    1. Remove BIO
    2. Configure default BGP rtmap action to deny on ECVA, ECVB, ECVD & ECVE
    3. Dissociate CNEs with ECVD and ECVE
    4. Remove Segment and Zone association
    5. Remove aws resources
    6. Configure aws vti cidr pool to default
    7. configure the AWS tunnel settings to default
    8. Remove the AWS subscriptions
    9. Update deployment page with default configurations for both the appliances
    10. Delete the segments
    11. Disabled VRF
    """
    def test_zz_vrf_aws_cne_cloud_wan_integration_teardown(self):
        self.removeBIO()
        self.configure_default_rtmap_to_subsh(self.sp1, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_deny)
        self.configure_default_rtmap_to_subsh(self.sp2, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_deny)
        self.configure_default_rtmap_to_subsh(self.sp3, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_deny)
        self.configure_default_rtmap_to_subsh(self.sp4, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_deny)
        self.remove_tp_aws_tgw_association(nepks=[self.nepk3, self.nepk4])
        self.delete_tp_aws_tgw_segment_zone_association()
        self.delete_aws_resources()
        self.configure_tp_aws_vti_cidr(self.vti_subnet_pool_def, self.vti_subnet_mask_def)
        self.configure_tp_aws_tunnel_settings(self.label_Voice)
        self.configure_tp_aws_interface_labels()
        self.delete_tp_aws_subscription()
        self.update_deployment_profile_vrf(self.sp1)
        self.update_deployment_profile_vrf(self.sp2)
        self.delete_segments()
        self.disable_vrf()
