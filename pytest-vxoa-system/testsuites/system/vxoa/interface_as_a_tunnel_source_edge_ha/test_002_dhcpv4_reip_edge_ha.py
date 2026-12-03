import time

import pytest
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_edge_ha,
    pytest.mark.test_002_dhcpv4_reip_edge_ha
]

class test_002_dhcpv4_reip_edge_ha(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify DHCPv4 Re-ip on WAN interface configured as Tunnel Source in Edge HA setup
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source and DORA Process Restart

    author: nikhitha

    steps:
    1. COnfigure DHCPv4 on WAN0 interface of Appliance A
    2. Wait for tunnels to come up
    3. Get initial Tunnel ID and Appliance IP from CLI
    4. Send Traffic and verify flows are going through
    5. Login to WANEM and bring down the Interface (next-hop unreachable)
    6. Bring up the WANEM interface
    7. Check tcpdump on Appliance to verify the DORA (Discover, Offer, Request, Acknowledge) process is happening
    8. Login to Appliance CLI and verify tunnel has same ID and has an DHCPv4 assigned IP
    9. Verify NATD status is Completed
    10. Send Traffic and verify flows are going through
    11. Restore original Static IP configuration on WAN0 interface

    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGC2'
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
             'value': 'to_SQA-AUTO17-ECVC_newoverlay'
             }
        ]
        self.intf_mode = 'dhcpv4'

    def before(self):
        self.step.genStep("Configure DHCPv4 on WAN0 interface of Appliance A")
        self.config_dhcp_ip_on_wan_intf(sp=self.sps[0], wan_intf='wan0', version=4, label='MPLS1')

        self.step.genStep("Wait for tunnels to come up")
        time.sleep(200)

    def restore(self):
        self.step.genStep("Restore original Static IP configuration on WAN0 interface")
        self.config_static_ip_on_wan_intf(sp=self.sps[0], ip=self.tb_params["ECVA-WAN0"], nexthop=self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf='wan0', version=4, label='MPLS1')
        time.sleep(120)

    def test_002_dhcpv4_reip_edge_ha(self):
        self.InterfaceAsTunnelSourceTemp()



