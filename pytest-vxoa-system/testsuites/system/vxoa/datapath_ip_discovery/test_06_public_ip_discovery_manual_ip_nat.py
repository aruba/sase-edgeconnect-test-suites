import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_ip_discovery_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_06_public_ip_discovery_manual_ip_nat
]
class TestPublicIpDiscoveryWithManualIpNat(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    VXOA-56896: Testcase to verify that the public IP discovery works with manual IP NAT option on wan interfaces
    author: mchavda
    """

    def test_06_public_ip_discovery_manual_ip_nat(self):

        self.enableNATFlagUnderDeployment(self.sps[0], nat1='', nat2='', nat3='')
        time.sleep(120)
        public_ips = self.getSpWanPublicIp(self.sps[0])
        time.sleep(120)
        for wanif in self.wan_interfaces:
            assert_true(public_ips[wanif] == '')

        self.enableNATFlagUnderDeployment(self.sps[0],
                                          nat1=self.drive_data['ecva-wan-public-ip'][0],
                                          nat2=self.drive_data['ecva-wan-public-ip'][1],
                                          nat3=self.drive_data['ecva-wan-public-ip'][2])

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
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]
        self.step.genStep("# Verify flow details on SP1")
        sp1_wan0_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][0],
                                                     portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp1_wan0_flow_detail)
        sp1_wan3_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][1],
                                                     portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp1_wan3_flow_detail)
        sp1_wan15_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][2],
                                                      portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp1_wan15_flow_detail)
        self.step.genInfo("Cloud portal IP: {0}".format(sp1_wan0_flow_detail[0][16]))
        self.step.genInfo("Cloud portal IP: {0}".format(sp1_wan3_flow_detail[0][16]))
        self.step.genInfo("Cloud portal IP: {0}".format(sp1_wan15_flow_detail[0][16]))

        public_ips = self.getSpWanPublicIp(self.sps[0])
        for wanif in self.wan_interfaces:
            self.step.genInfo(public_ips[wanif])
            assert_true(public_ips[wanif])

