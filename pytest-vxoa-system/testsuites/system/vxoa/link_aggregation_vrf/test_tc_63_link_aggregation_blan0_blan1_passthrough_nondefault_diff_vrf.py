import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation_vrf,
    pytest.mark.test_tc_63_link_aggregation_blan0_blan1_passthrough_nondefault_diff_vrf
]
class TestLinkAggregationBlan0Blan1PassthroughNonDefaultDiffVrf(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-59773: Test case to verify the flows with link aggregation blan0 blan1 interfaces with out BIO in non default different segment.
    author: gboga
    """

    def init(self):

        self.red_segment = self.all_segments[0]
        self.src_segment = self.red_segment
        self.dst_segment = self.red_segment
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        self.src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        self.dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"

        self.expected_tcp_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'tcp'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': self.src_seg},
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.dst_seg
             }
        ]

        self.expected_udp_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'udp'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': self.src_seg},
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.dst_seg
             }
        ]

        self.expected_icmp_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': self.src_seg},
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.dst_seg
             }
        ]

    def config(self):
        self.vrfs_sp1 = [self.all_segments[0], self.all_segments[0]]
        self.vrfs_sp2 = [self.all_segments[0], self.all_segments[0]]
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp2, zones=self.zones)
        self.addIntersegment_DNAT(src_segment=self.src_segment, dst_segment=self.dst_segment, dst_ip=self.dnat_dest_ip1, priority="20000")
        self.addIntersegment_DNAT(src_segment=self.src_segment, dst_segment=self.dst_segment, dst_ip=self.dnat_dest_ip2, priority="21000")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.src_segment, dst_segment=self.dst_segment, action="allow")
    
    def test_tc_63_link_aggregation_blan0_blan1_passthrough_nondefault_diff_vrf(self):

        self.config()
        self.configurePassthroughUnshaped()
        self.vxoalinkaggregationvalidation()
        self.src_ip = self.src_ip1
        self.dst_ip = self.dst_ip1
        self.vxoalinkaggregationvalidation()

    def tearDown(self):
        self.abortTraffic()
        self.step.genStep("Delete configured route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
