import pytest
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_dhcpv4_dhcpv6,
    pytest.mark.test_002_dhcpv4_dhcpv6_reip_non_default_segment
]

class test_002_dhcpv4_dhcpv6_reip_non_default_segment(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify DHCPv4_DHCPv6 Re-ip on WAN interface configured as Tunnel Source with Non-default Segment
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source

    author: nikhitha

    steps:
    1. Enable Segmentation
    2. Add new Segment
    3. Create Firewall zone policy for new Segment
    4. Configure Inter Segment Routing and DNAT
    5. Change Segment in deployment page of appliance A to new Segment
    6. Get initial Tunnel ID and Appliance IP from CLI
    7. Send Traffic and verify flows are going through
    8. Login to WANEM and bring down the Interface (next-hop unreachable)
    9. Bring up the WANEM interface
    10. Check tcpdump on Appliance to verify the DORA (Discover, Offer, Request, Acknowledge) and SARR (Solicit, Advertise, Request, Reply) process is happening
    11. Login to Appliance CLI and verify tunnel has same ID and has an DHCPv4 assigned IP
    12. Verify NATD status is Completed
    13. Send Traffic and verify flows are going through

    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]
        self.vrf_segment = 'Red'
        self.intf_mode = 'dhcpv4_dhcpv6'

    def before(self):
        """
        Configure Non-Default Segment related settings before test execution
        """
        self.enable_vrf()
        self.add_segments(segments=[self.vrf_segment])
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrf_segment, dst_segment="Default")
        ip_parts = self.tb_params[self.dst_tg + '-ETH1'].split('.')
        ip_parts[-1] = '0/24'
        dest_seg_ip = '.'.join(ip_parts)
        self.addIntersegment_DNAT(src_segment=self.vrf_segment, dst_segment="Default", dst_ip=dest_seg_ip)
        self.enableSubnetSharing_vrf(sps=[self.sps[0]])
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, all_update=False, zone_update=True, interfaces=["lan0"], vrfs=[self.vrf_segment], zones=["Default"])
        self.expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'newoverlay'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO11-ECVB_newoverlay'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': self.vrf_segment + " (" + str(self.get_segment_id(segment=self.vrf_segment)) + ")"
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             }
        ]

    def restore(self):
        """
        Restore Non-Default Segment related settings after test execution
        """
        self.delete_segments()
        self.disable_vrf()

    def test_002_dhcpv4_dhcpv6_reip_non_default_segment(self):
        self.InterfaceAsTunnelSourceTemp()



