import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_lan_integration_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw_lan_int,
    pytest.mark.test_zz_vrf_aws_tgw_lan_integration_teardown
]
class TestVrfAwsTgwLanIntegrationTeardown(SystemVxoaAwsTgwLanIntegrationTemp, TestCase):
    """
    VXOA-77704: Testcase to clean up AWS lan tgw integration configuration
    Testcase: Test_01
    author: mchavda
    Category/group: aws_lan_tgw_ingeration
    Feature: AWS Lan Transit Gateway group
    Supported version: 9.5.2 & above
    Test steps:
    1. Remove BIO
    2. Configure default BGP rtmap action to deny on ECVA & ECVB
    3. Dissociate "transit-gateway-California-sqa" in ECVA and "transit-gateway-ohio-sqa" with ECVB
    4. Verify the tunnels are deleted
    5. Remove aws resources
    6. Remove segment zone association
    7. Configure aws vti cidr pool to default
    8. configure the AWS tunnel settings to default
    9. Remove the AWS subscriptions
    10. Remove interface labels on deployment page of ECVA, ECVB, ECVD & ECVE
    11. Update deployment page with default configurations for both the appliances
    12. Delete the segments
    13. Disabled VRF
    """
    def test_zz_vrf_aws_tgw_lan_integration_teardown(self):
        self.removeBIO()
        self.configure_default_rtmap_to_subsh(self.sp1, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_deny)
        self.configure_default_rtmap_to_subsh(self.sp2, self.rdist_route_to_sdwan_fabric_name, self.def_prio_65535,
                                              self.set_action_deny)
        self.remove_tp_aws_tgw_association(nepks=[self.nepk1, self.nepk2])
        self.delete_aws_resources()
        self.delete_tp_aws_tgw_segment_zone_association()
        self.configure_tp_aws_vti_cidr(self.vti_subnet_pool_def, self.vti_subnet_mask_def)
        self.configure_tp_aws_tunnel_settings(self.label_Voice)
        self.configure_tp_aws_interface_labels()
        self.delete_tp_aws_subscription()
        self.update_deployment_profile_vrf(self.sp1)
        self.update_deployment_profile_vrf(self.sp2)
        self.delete_segments()
        self.disable_vrf()
