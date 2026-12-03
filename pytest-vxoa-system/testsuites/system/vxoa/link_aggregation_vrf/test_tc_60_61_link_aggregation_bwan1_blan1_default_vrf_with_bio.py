import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation_vrf,
    pytest.mark.test_tc_60_61_link_aggregation_bwan1_blan1_default_vrf_with_bio
]
class TestLinkAggregationBwan1Blan1DefaultVrfWithBio(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-59768: Test case to verify the flows with link aggregation bwan1 blan1 interfaces with BIO in default segment.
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
        self.src_ip = self.src_ip1
        self.dst_ip = self.dst_ip1

        self.expected_tcp_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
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
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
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
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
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

    def test_tc_60_61_link_aggregation_bwan1_blan1_default_vrf_with_bio(self):

        self.createBIO(BIOdetail=self.biodetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        self.enableSubnetSharing(self.sps)
        self.vxoalinkaggregationvalidation()

    def tearDown(self):
        self.abortTraffic()
        self.gmsrest.removeApplyOverlay()
        time.sleep(60)
        self.gmsrest.delOverlays()
