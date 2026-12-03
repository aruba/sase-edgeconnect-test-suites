import pytest
import time
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_edge_ha,
    pytest.mark.test_001_static_reip_edge_ha
]

class test_001_static_reip_edge_ha(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify Static Re-ip on WAN interface configured as Tunnel Source in Edge HA setup
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source

    author: nikhitha

    steps:
        1. Get initial Tunnel ID and Appliance IP from CLI
        2. Send Traffic and verify flows are going through
        3. Re-ip WAN0 interface with different Static IP
        4. Verify Tunnel has same Tunnel ID and the given Static IP
        5. Verify NATD status is Completed
        6. Send Traffic and verify flows are going through
        7. Restore original Static IP configuration on WAN0 interface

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
        self.intf_mode = 'static'

    def restore(self):
        self.step.genStep("Restore original Static IP configuration on WAN0 interface")
        self.config_static_ip_on_wan_intf(sp=self.sps[0], ip=self.tb_params["ECVA-WAN0"], nexthop=self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf='wan0', version=4, label='MPLS1')
        time.sleep(200)

    def test_001_static_reip_edge_ha(self):
        self.InterfaceAsTunnelSourceTemp()
