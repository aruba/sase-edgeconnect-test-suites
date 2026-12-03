import pytest
import time
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_static,
    pytest.mark.test_003_static_reip_non_default_zone
]

class test_003_static_reip_non_default_zone(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify Static Re-ip on WAN interface configured as Tunnel Source in Non-default zone
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source

    author: nikhitha

    steps:
    1. Enable Segmentation
    2. Create a new Firewall Zone
    3. Create Firewall zone policy to allow traffic between default and new zone
    4. Change zone of lan0 interface to new zone in deployment of appliance A
    5. Get initial Tunnel ID and Appliance IP from CLI
    6. Send Traffic and verify flows are going through
    7. Re-ip wan0 interface using a different Static IP
    8. Verify Tunnel has same Tunnel ID and the given Static IP
    9. Verify NATD status is Completed
    10. Send Traffic and verify flows are going through
    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]
        self.zone_name = 'Zone1'
        self.intf_mode = 'static'

    def before(self):
        """
        Prepare for Non-default Zone related settings before test execution
        """
        self.enable_vrf()
        self.add_zones(zones=[self.zone_name])
        self.addSecurityPolicy_vrf(src_zone=self.zone_name, dst_zone="Default", src_segment="Default",
                                   dst_segment="Default")
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, all_update=False, zone_update=True,
                                           interfaces=['lan0'], vrfs=['Default'], zones=[self.zone_name])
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
             'sub_section': 'Security',
             'flow_field': 'Flow Source Zone',
             'value': self.zone_name + ' (' + str(
                 self.get_zone_id_vrf(segment_name="Default", zone_name=self.zone_name)) + ')'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Dest Zone',
             'value': 'Default (0)'
             }
        ]

    def restore(self):
        self.update_deployment_profile(sp=self.sps[0], all_update=False, zone_update=True, interfaces=['lan0'],
                                       zones=["Default"])
        self.delete_zones([self.zone_name])
        self.disable_vrf()
        self.config_static_ip_on_wan_intf(sp=self.sps[0], ip=self.tb_params["ECVA-WAN0"],
                                          nexthop=self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf='wan0', version=4,
                                          label='MPLS1')
        time.sleep(200)

    def test_003_static_reip_non_default_zone(self):
        self.InterfaceAsTunnelSourceTemp()

