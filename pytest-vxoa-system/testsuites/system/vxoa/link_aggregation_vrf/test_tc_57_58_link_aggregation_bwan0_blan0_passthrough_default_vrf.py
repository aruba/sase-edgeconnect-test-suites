import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation_vrf,
    pytest.mark.test_tc_57_58_link_aggregation_bwan0_blan0_passthrough_default_vrf
]
class TestLinkAggregationBwan0Blan0PassthroughDefaultVrf(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-59767: Test case to verify the flows with link aggregation bwan0 blan0 interfaces with out BIO in default segment.
    author: gboga
    """

    def init(self):
        self.default_segment = ["Default"]
        self.src_segment = self.default_segment[0]
        self.dst_segment = self.default_segment[0]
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

    def test_tc_57_58_link_aggregation_bwan0_blan0_passthrough_default_vrf(self):

        self.configurePassthroughUnshaped()
        self.vxoalinkaggregationvalidation()

    def tearDown(self):
        self.abortTraffic()
        self.step.genStep("Delete configured route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
