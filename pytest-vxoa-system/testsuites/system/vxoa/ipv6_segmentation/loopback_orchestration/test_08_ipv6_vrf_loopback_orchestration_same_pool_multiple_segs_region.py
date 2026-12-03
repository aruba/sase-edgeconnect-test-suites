import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_08_ipv6_vrf_loopback_orchestration_same_pool_multiple_segs_region
]
class test_08_ipv6_vrf_loopback_orchestration_same_pool_multiple_segs_region(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4325:
    Description:
    Configure same IPv6 loopback address multiple segs pools and check if they are assigned to appliances.
    Configure the same IPv6 address in default and non-default segment and check the reachability

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        Both appliances are in test1 region in setup case itself.
        1.Configure IPv6 loopback pool in default segment, label, default zone and management IP on test1 region
        2.Configure IPv6 loopback pool in non default segment, label, default zone and management IP on test1 region
        3.Verify loopback interface created on appliances accordingly
        4.Send traffic from tg to corresponding loopback interfaces and verify reachability.
    """
    def init(self):
        self.seg = self.all_segments[0]
        self.zone = "Default"
        self.config = {
            "seg": ["Default", self.all_segments[0]],
            "zone": ["Default", "Default"],
            "label": ["Voice", "Voice"],
            "ipv": ["ipv6", "ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}', f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}' ],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [20000,20001],
            "region": [self.regions[0],self.regions[0]] #test1 and test2
            }

    def test_08_ipv6_vrf_loopback_orchestration_same_pool_multiple_segs_region(self):
        self.step.genStep('Create 2 loopback orch entries with ipv6 on Default  and non default segment')
        self.create_loopback_orch(self.config)
        self.step.genStep('Verify flows for default segment loopback interfaces')
        apps_lo_ipv6_default_seg = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps) #ipv6 verification
        apps_lo_ipv6_seg = self.verify_loopback_interfaces(self.config, index=1, sps=self.sps) #ipv6 verification
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6_default_seg[self.sps[0]['name']])
        time.sleep(90)
        self.verify_flows("Default", apps_lo_ipv6_default_seg[self.sps[0]['name']])

        self.addIntersegment_DNAT("Default", self.all_segments[0], f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}',
                                  priority="20001")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="allow")
        time.sleep(160)
        self.step.genStep('Verify flows for non default segment loopback interfaces')
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6_seg[self.sps[0]['name']])
        self.verify_flows(self.seg, apps_lo_ipv6_seg[self.sps[0]['name']])

    def verify_flows(self, dest_seg="Default", dest_ip=None):
        self.step.genStep('verify flows')
        seg_id = self.get_segment_id(segment=dest_seg)
        seg = dest_seg + " (" + str(seg_id) + ")"
        zone_id = self.get_zone_id_vrf(segment_name=dest_seg, zone_name=self.zone)
        zone = self.zone+ " (" + str(zone_id) + ")"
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
             'value': "Default (0)"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Dest Zone',
             'value': zone
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tga_v6_ip, dst_ip=dest_ip, port="0", sp=self.sps[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

    def clear_config(self):
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="deny")
        self.deleteIntersegment_DNAT(segment="Default")
