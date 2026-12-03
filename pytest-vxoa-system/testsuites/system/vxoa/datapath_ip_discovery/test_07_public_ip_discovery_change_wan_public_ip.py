import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_ip_discovery_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_07_public_ip_discovery_change_wan_public_ip
]
class TestPublicIpDiscoveryChangeWanPublicIp(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    VXOA-56897: Testcase with auto NAT setting, change the public IP address of wan interface and verify that the correct public IP is detected
    author: mchavda
    """

    def test_07_public_ip_discovery_change_wan_public_ip(self):

        self.enableNATFlagUnderDeployment(self.sps[0], nat1='', nat2='', nat3='')
        time.sleep(120)
        public_ips = self.getSpWanPublicIp(self.sps[0])
        time.sleep(120)
        wan_interfaces = [i.split('-')[-1] for i in self.drive_data['sqa3_wan_interfaces']]
        for wanif in self.wan_interfaces:
            assert_true(public_ips[wanif] == '')

        self.enableNATFlagUnderDeployment(self.sps[0], nat1='auto', nat2='auto', nat3='auto')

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

        self.waitForPublicIpDiscovery(self.sps[0], wan_interfaces[0], self.drive_data['ecva-wan-public-ip'][0])
        public_ips = self.getSpWanPublicIp(self.sps[0])
        for wanif in wan_interfaces:
            self.step.genInfo(public_ips[wanif])
            assert_true(public_ips[wanif])

        self.disassociate_address(0, address=self.sqa3_ecva_wan0)
        self.disassociate_address(0, address=self.sqa3_ecva_wan3)
        self.disassociate_address(0, address=self.sqa3_ecva_wan15)
        self.allocation1, self.association1 = self.allocateAndAssociateElasticIp(0, self.sqa3_wan0, self.sqa3_ecva_wan0)
        self.allocation2, self.association2 = self.allocateAndAssociateElasticIp(0, self.sqa3_wan3, self.sqa3_ecva_wan3)
        self.allocation3, self.association3 = self.allocateAndAssociateElasticIp(0, self.sqa3_wan15, self.sqa3_ecva_wan15)
        self.step.genInfo(self.allocation1)
        self.step.genInfo(self.association1)
        self.step.genInfo(self.allocation1['PublicIp'])
        self.step.genInfo(self.allocation2['PublicIp'])
        self.step.genInfo(self.allocation3['PublicIp'])
        new_public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], wan_interfaces[0], self.allocation1['PublicIp'])
        assert_true(new_public_ip1 == self.allocation1['PublicIp'])
        new_public_ip2 = self.waitForPublicIpDiscovery(self.sps[0], wan_interfaces[1], self.allocation2['PublicIp'])
        assert_true(new_public_ip2 == self.allocation2['PublicIp'])
        new_public_ip3 = self.waitForPublicIpDiscovery(self.sps[0], wan_interfaces[2], self.allocation3['PublicIp'])
        assert_true(new_public_ip3 == self.allocation3['PublicIp'])

        self.disassociateAndReleaseElasticIp(0, self.association1['AssociationId'], self.allocation1['AllocationId'])
        self.disassociateAndReleaseElasticIp(0, self.association2['AssociationId'], self.allocation2['AllocationId'])
        self.disassociateAndReleaseElasticIp(0, self.association3['AssociationId'], self.allocation3['AllocationId'])

        self.associate_address(0, self.sqa3_wan0, address=self.sqa3_ecva_wan0)
        self.associate_address(0, self.sqa3_wan3, address=self.sqa3_ecva_wan3)
        self.associate_address(0, self.sqa3_wan15, address=self.sqa3_ecva_wan15)
        old_public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], wan_interfaces[0], self.drive_data['ecva-wan-public-ip'][0])
        old_public_ip2 = self.waitForPublicIpDiscovery(self.sps[0], wan_interfaces[1], self.drive_data['ecva-wan-public-ip'][1])
        old_public_ip3 = self.waitForPublicIpDiscovery(self.sps[0], wan_interfaces[2], self.drive_data['ecva-wan-public-ip'][2])
        assert_true(old_public_ip1 == self.drive_data['ecva-wan-public-ip'][0])
        assert_true(old_public_ip2 == self.drive_data['ecva-wan-public-ip'][1])
        assert_true(old_public_ip3 == self.drive_data['ecva-wan-public-ip'][2])
