import pytest
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_dhcpv4_dhcpv6,
    pytest.mark.test_006_dhcpv4_dhcpv6_reip_stateful_snat_fw_mode
]


class test_006_dhcpv4_dhcpv6_reip_stateful_snat_fw_mode(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify DHCPv4_DHCPv6 Re-ip on WAN interface configured as Tunnel Source in Stateful+SNAT Firewall mode
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source

    author: nikhitha

    steps:
    1. Set the Firewall Mode on wan0 interface of Appliance A as Stateful+SNAT
    2. Get initial Tunnel ID and Appliance IP from CLI
    3. Send Traffic and verify flows are going through
    4. Login to WANEM and bring down the Interface (next-hop unreachable)
    5. Bring up the WANEM interface
    6. Check tcpdump on Appliance to verify the DORA (Discover, Offer, Request, Acknowledge) and SARR (Solicit, Advertise, Request, Reply) process is happening
    7. Login to Appliance CLI and verify tunnel has same Tunnel ID
    8. Verify NATD status is Completed
    9. Send Traffic and verify flows are going through
    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]
        self.firewall_mode = 'StatefulSNAT'
        self.intf_mode = 'dhcpv4_dhcpv6'

    def before(self):
        self.update_deployment_profile(sp=self.sps[0], all_update=False, fwmode_update=True, interfaces=['wan0'], fwmodes=[self.firewall_mode])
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

    def restore(self):
        self.update_deployment_profile(sp=self.sps[0], all_update=False, fwmode_update=True, interfaces=['wan0'], fwmodes=['AllowAll'])

    def test_006_dhcpv4_dhcpv6_reip_stateful_snat_fw_mode(self):
        self.InterfaceAsTunnelSourceTemp()