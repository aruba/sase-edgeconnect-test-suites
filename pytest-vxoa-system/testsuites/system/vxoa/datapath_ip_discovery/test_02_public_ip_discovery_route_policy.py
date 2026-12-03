import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_ip_discovery_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_02_public_ip_discovery_route_policy
]
class TestPublicIpDiscoveryMatchRoutePolicy(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    VXOA-56485: Testcase to create a manual route policy to match portal traffic and verify that no flow going to portal should match this rule
    author: mchavda
    """
    def test_02_public_ip_discovery_route_policy(self):
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO3, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO4, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO5, sps=[self.sp1, self.sp2])

        self.step.genStep("Add route policy on all appliances")
        self.createRoutePolicies()

        self.step.genStep("Change the URL for portal on appliances")
        self.applianceOperationConfig(self.portal_host_alt, self.sp1)
        self.applianceOperationConfig(self.portal_host_alt, self.sp2)
        self.step.genStep("Sleep for 340 secs")
        for i in range(340):
            self.step.genInfo(i + 1)
            time.sleep(1)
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
        self.step.genStep("Verify flow results")
        wan0_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][0],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan0_flow_detail)
        wan3_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][1],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan3_flow_detail)
        wan15_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][2],
                                                  portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan15_flow_detail)
