import pytest
import time
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_mini,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_static,
    pytest.mark.test_001_static_reip
]

class test_001_static_reip(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify Static Re-ip on WAN interface configured as Tunnel Source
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
        self.intf_mode = 'static'

    def restore(self):
        self.config_static_ip_on_wan_intf(sp=self.sps[0], ip=self.tb_params["ECVA-WAN0"], nexthop=self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf='wan0', version=4, label='MPLS1')
        time.sleep(200)

    def test_001_static_reip(self):
        self.InterfaceAsTunnelSourceTemp()
