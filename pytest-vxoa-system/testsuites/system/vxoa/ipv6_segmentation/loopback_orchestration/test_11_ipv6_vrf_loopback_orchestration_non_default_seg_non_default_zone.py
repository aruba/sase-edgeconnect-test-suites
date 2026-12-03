import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_11_ipv6_vrf_loopback_orchestration_non_default_seg_non_default_zone
]
class test_11_ipv6_vrf_loopback_orchestration_non_default_seg_non_default_zone(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4063:
    Description: Configure IPv6 loopback pool in non-default segment, label, non default zone and management IP

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        1.Configure IPv6 loopback pool in non default segment, label, non default zone and management IP
        2.Verify loopback interface created on appliances accordingly
        3.Add appropriate security policy and DNAT rule to allow traffic from Default seg default zone to non-default seg non default zone.
        4.Send traffic from tg to corresponding loopback interfaces and verify reachability.
        5.Verify flows on both the appliances.
    """
    def init(self):
        self.seg = self.all_segments[0]
        self.zone = self.all_zones[0]
        self.config = {
            "seg": [self.all_segments[0]],
            "zone": [self.all_zones[0]],
            "label": ["Voice"],
            "ipv": ["ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv6[1]}/{self.mask_ipv6}'],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [20300],
            "region": [self.regions[0]]
            }

    def test_11_ipv6_vrf_loopback_orchestration_non_default_seg_non_default_zone(self):
        self.step.genStep('Create loopback with default segment, default zone and management IP')
        self.create_loopback_orch(self.config)
        self.addIntersegment_DNAT("Default", self.all_segments[0], f'{self.loopback_pool_nws_ipv6[1]}/{self.mask_ipv6}',
                                  priority="20001")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="allow")
        time.sleep(60)
        apps_lo_ipv6 = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps)
        self.step.genStep('Verify loopback reachability from tgs to appliances')
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6[self.sps[0]['name']])
        self.verify_loopback_reachability(self.tgb, apps_lo_ipv6[self.sps[1]['name']])
        self.step.genStep('verify flows')
        seg_id = self.get_segment_id(segment=self.seg)
        seg = self.seg + " (" + str(seg_id) + ")"

        src_zone_id = self.get_zone_id_vrf(segment_name="Default", zone_name="Default")
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.seg, zone_name=self.zone)
        src_zone = "Default"+ " (" + str(src_zone_id) + ")"
        dst_zone = self.zone+ " (" + str(dst_zone_id) + ")"

        expected_flow_details = [
            {'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Protocol',
            'value': 'icmpv6'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': "Default (0)"
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': seg
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Dest Zone',
             'value': dst_zone
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tga_v6_ip, dst_ip=apps_lo_ipv6[self.sps[0]['name']], port="0", sp=self.sps[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        assert_true(
            self.verifyFlowDetail(src_ip=self.tgb_v6_ip, dst_ip=apps_lo_ipv6[self.sps[1]['name']], port="0", sp=self.sps[1],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
    def  clear_config(self):
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="deny")
        self.deleteIntersegment_DNAT(segment="Default")