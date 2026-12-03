import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw,
    pytest.mark.test_zz_vrf_aws_tgw_teardown
]
class TestVrfAwsTgwTeardown(SystemVxoaAwsTgwTemp, TestCase):
    """
    VXOA-74786: Testcase to clean up AWS tgw configuration
    author: mchavda
    Category/group: aws_tgw
    Feature: AWS Transit Gateway group
    Supported version: 9.1.x
    Test steps:
    1. Removed BIO
    2. Restore Internal subnets
    3. Restore the labels
    4. Remove services in the available policies in BIO breakout config
    5. Remove the AWS subscriptions
    6. Update deployment page with default configurations for both the appliances
    """
    def test_zz_vrf_aws_tgw_teardown(self):
        self.removeBIO()
        self.modify_internal_subnets(subnet_to_add=[self.internal_subnets[0]])
        self.configure_tp_aws_interface_labels()
        data = {"wan": {"1": {"name": "MPLS1", "active": 'true', "topology": 0},
                        "2": {"name": "INET1", "active": 'true', "topology": 0},
                        "3": {"name": "LTE", "active": 'true', "topology": 2},
                        "6": {"name": "INET2", "active": 'true', "topology": 0},
                        "7": {"name": "MPLS2", "active": 'true', "topology": 0},
                        "8": {"name": "INET3", "active": 'true', "topology": 0}},
                "lan": {"4": {"name": "Voice", "active": 'true', "topology": 0},
                        "5": {"name": "Data", "active": 'true', "topology": 0}}}
        self.set_label(data=data)
        self.add_services_name()
        self.delete_tp_aws_subscription()
        self.update_deployment_profile_vrf(self.sp1)
        self.update_deployment_profile_vrf(self.sp2)
