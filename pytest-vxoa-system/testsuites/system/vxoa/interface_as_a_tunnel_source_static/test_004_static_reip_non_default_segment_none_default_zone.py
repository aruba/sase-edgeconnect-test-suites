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
    pytest.mark.test_004_static_reip_non_default_segment_none_default_zone
]


class test_004_static_reip_non_default_segment_none_default_zone(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify Static Re-ip on WAN interface configured as Tunnel Source in Non-default segment and Non-default zone
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source
    author: nikhitha

    steps:
    1. Enable Segmentation
    2. Create a new Segment
    3. Create a new Firewall Zone
    4. Create Firewall zone policy to allow traffic between default and new zone and between segments
    5. Configure Inter Segment Routing and DNAT
    6. Change segment and zone of lan0 interface to new Segment and new zone in deployment of appliance A
    7. Get initial Tunnel ID and Appliance IP from CLI
    8. Send Traffic and verify flows are going through
    9. Re-ip wan0 interface using a different Static IP
    10. Verify Tunnel has same Tunnel ID and the given Static IP
    11. Verify NATD status is Completed
    12. Send Traffic and verify flows are going through

    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]
        self.vrf_segment = 'Red'
        self.zone_name = 'Zone1'
        self.intf_mode = 'static'

    def before(self):
        """
        Prepare for Non-default Segment and Non-default Zone related settings before test execution
        """
        self.enable_vrf()
        self.add_segments(segments=[self.vrf_segment])
        self.add_zones(zones=[self.zone_name])
        self.addSecurityPolicy_vrf(src_zone=self.zone_name, dst_zone="Default", src_segment=self.vrf_segment,
                                   dst_segment="Default")
        ip_parts = self.tb_params[self.dst_tg + '-ETH1'].split('.')
        ip_parts[-1] = '0/24'
        dest_seg_ip = '.'.join(ip_parts)
        self.addIntersegment_DNAT(src_segment=self.vrf_segment, dst_segment="Default", dst_ip=dest_seg_ip)
        self.enableSubnetSharing_vrf(sps=[self.sps[0]])
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, all_update=False, zone_update=True,
                                           interfaces=["lan0"], vrfs=[self.vrf_segment], zones=[self.zone_name])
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
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Source Zone',
             'value': self.zone_name + ' (' + str(
                 self.get_zone_id_vrf(segment_name=self.vrf_segment, zone_name=self.zone_name)) + ')'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Dest Zone',
             'value': 'Default (0)'
             }
        ]

    def restore(self):
        """
        Restore Non-Default Segment and Non-default Zone related settings after test execution
        """
        self.update_deployment_profile(sp=self.sps[0], all_update=False, zone_update=True, interfaces=['lan0'],
                                       vrfs=["Default"], zones=["Default"])
        self.delete_segments()
        self.delete_zones([self.zone_name])
        self.disable_vrf()
        self.config_static_ip_on_wan_intf(sp=self.sps[0], ip=self.tb_params["ECVA-WAN0"],
                                          nexthop=self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf='wan0', version=4,
                                          label='MPLS1')
        time.sleep(200)

    def test_004_static_reip_non_default_segment_none_default_zone(self):
        self.InterfaceAsTunnelSourceTemp()
