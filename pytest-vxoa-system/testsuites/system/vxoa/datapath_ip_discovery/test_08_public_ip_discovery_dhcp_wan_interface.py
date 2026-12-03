import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_ip_discovery_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_08_public_ip_discovery_dhcp_wan_interface
]
class TestPublicIpDiscoverDhcpWanInterface(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    VXOA-56898: Testcase to verify that public IP discovery works with DHCP wan interface
    author: mchavda
    """
    def test_08_public_ip_discovery_dhcp_wan_interface(self):

        self.enableDhcpUnderDeployment(self.sps[0], ip=self.sqa3_ecva_wan0_ip, mask='24',
                                       wanNexthop=self.sqa3_ecva_wan0_ip_nexthop, dhcp=False, intf_mode="static",
                                       behind_nat='')
        self.enableNATFlagUnderDeployment(self.sps[0], nat1='', nat2='', nat3='')
        time.sleep(120)
        public_ips = self.getSpWanPublicIp(self.sps[0])
        time.sleep(120)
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
        wan0_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][0],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan0_flow_detail)
        wan3_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][1],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan3_flow_detail)
        wan15_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][2],
                                                  portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(wan15_flow_detail)

        public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0],
                                                   self.drive_data['ecva-wan-public-ip'][0])
        assert_true(public_ip1 == self.drive_data['ecva-wan-public-ip'][0])
        public_ip2 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[1],
                                                   self.drive_data['ecva-wan-public-ip'][1])
        assert_true(public_ip2 == self.drive_data['ecva-wan-public-ip'][1])
        public_ip3 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[2],
                                                   self.drive_data['ecva-wan-public-ip'][2])
        assert_true(public_ip3 == self.drive_data['ecva-wan-public-ip'][2])

        self.enableDhcpUnderDeployment(self.sps[0], ip='', mask='', wanNexthop='', dhcp=True, behind_nat='auto')
        public_ip1 = self.waitForPublicIpDiscovery(self.sps[0], self.wan_interfaces[0],
                                                   self.drive_data['ecva-wan-public-ip'][0])
        assert_true(public_ip1 == self.drive_data['ecva-wan-public-ip'][0])
        self.update_deployment_profile_vrf(self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
