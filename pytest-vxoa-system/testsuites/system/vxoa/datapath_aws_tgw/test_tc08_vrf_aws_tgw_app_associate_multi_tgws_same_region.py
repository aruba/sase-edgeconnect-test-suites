import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_aws_tgw_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_aws_tgw,
    pytest.mark.test_tc08_vrf_aws_tgw_app_associate_multi_tgws_same_region,
    pytest.mark.skip()
]
class TestVrfAwsTgwAppAssociateMultiTgwsSameRegion(SystemVxoaAwsTgwTemp, TestCase):
    """
    Testcase to verify multiple transit gateways in the same region, not completed
    author: mchavda
    Category/group: aws_tgw
    Feature: AWS Transit Gateway group
    Supported version: 9.1.x
    Test steps:
    Pre-requisite: A TGW should be created on AWS. "TGW_Mumbai" is already created on AWS.
    1. Create transit gateway
    2. Verify transit gateway created successfully
    3. Delete the transit gateway in the teardown
    """

    def init(self):
        self.wan_labels_id = self.get_label_id()
        self.TGW_label_id = self.wan_labels_id[self.label_TGW]
        self.TGW2_label_id = self.wan_labels_id[self.label_TGW2]

    def test_tc08_vrf_aws_tgw_app_associate_multi_tgws_same_region(self):
        tgw_data = self.create_transit_gateway(self.ec2client_ap_south, name=self.tgw_mumbai_auto,
                                    amazon_side_asn=self.tgw_mumbai_auto_asn)
        self.step.genInfo(tgw_data)
        self.step.genInfo(self.get_transit_gateway(self.ec2client_ap_south, self.tgw_mumbai_auto))
        tgw_mumbai_id = self.get_tgw_id_by_name([self.tgw_mumbai_name, self.tgw_mumbai_auto])
        self.step.genInfo(tgw_mumbai_id)

    def tearDown(self):
        self.delete_transit_gateway(self.ec2client_ap_south, self.tgw_mumbai_auto)
