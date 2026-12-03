import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_ip_discovery_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_01_public_ip_discovery_build_in_policy
]
class TestPublicIpDiscoveryBuiltInPolicy(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    VXOA-56479: Testcase to verify that the flows to lab_credentials.get('portal_host') goes through built-in policy
    author: mchavda
    """
    def test_01_public_ip_discovery_build_in_policy(self):
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO3, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO4, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO5, sps=[self.sp1, self.sp2])

        self.step.genStep("Change the URL for portal on appliances")
        self.applianceOperationConfig(self.portal_host_alt, self.sp1)
        self.applianceOperationConfig(self.portal_host_alt, self.sp2)
        self.step.genStep("Sleep for 340 secs")
        time.sleep(340)
        self.step.genStep("Change the correct URL for portal on appliances")
        self.applianceOperationConfig(self.portal_host, self.sp1)
        self.applianceOperationConfig(self.portal_host, self.sp2)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Map Name',
             'value': 'Built-in Policy'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Priority in Map',
             'value': '65508'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'pass-through-unshaped'
             }
        ]

        wan0_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][0],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan0_flow_detail)
        wan3_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][1],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan3_flow_detail)
        wan15_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][2],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan15_flow_detail)