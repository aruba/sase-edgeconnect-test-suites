import pytest
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_mini,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_dhcpv4_dhcpv6,
    pytest.mark.test_001_dhcpv4_dhcpv6_reip
]

class test_001_dhcpv4_dhcpv6_reip(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify DHCPv4_DHCPv6 Re-ip on WAN interface configured as Tunnel Source
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source and DORA Process Restart

    author: nikhitha

    steps:
    1. Get initial Tunnel ID and Appliance IP from CLI
    2. Send Traffic and verify flows are going through
    3. Login to WANEM and bring down the Interface (next-hop unreachable)
    4. Bring up the WANEM interface
    5. Check tcpdump on Appliance to verify the DORA (Discover, Offer, Request, Acknowledge) and SARR (Solicit, Advertise, Request, Reply) process is happening
    6. Login to Appliance CLI and verify tunnel has same ID and has an DHCPv4 and DHCPv6 assigned IP
    7. Verify NATD status is Completed
    8. Send Traffic and verify flows are going through

    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]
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
             }
        ]
        self.intf_mode = 'dhcpv4_dhcpv6'

    def test_001_dhcpv4_dhcpv6_reip(self):
        self.InterfaceAsTunnelSourceTemp()
