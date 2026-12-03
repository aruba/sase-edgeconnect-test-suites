import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_internal_subnet_breakout,
    pytest.mark.test_tc08_non_default_vrf_no_internet_breakout
]
class TestNonDefaultvrfNoInternetBreakout(SystemVrfInternalSubnetBreakoutTemp, TestCase):
    """
    Testcase to check internet traffic flow without BIO from non default vrf
    author: srath
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs = ["red"]
        self.zones = ["Default"]
        self.src_segment = "red"
        self.dst_segment1 = "red"
        self.dst_segment2 = "Default"

    def test_tc08_non_default_vrf_no_internet_breakout(self):
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id1 = self.get_segment_id(segment=self.dst_segment1)
        dst_seg_id2 = self.get_segment_id(segment=self.dst_segment2)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg1 = self.dst_segment1 + " (" + str(dst_seg_id1) + ")"
        dst_seg2 = self.dst_segment2 + " (" + str(dst_seg_id2) + ")"
        expected_flow_detail_internet1 = [
            {'section': 'Internet',
             'sub_section': 'Internet',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg1
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'pass-through (NO ROUTE)'
             }
        ]

        expected_flow_detail_internet2 = [
            {'section': 'Internet',
             'sub_section': 'Internet',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg2
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             }
        ]
        self.gmsrest.removeApplyOverlay()
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.add_route_vrf(sps=[self.sp1], prefix=(lab_credentials.get('ip_0385') + '/32'), nexthop=self.route_nexthop, interface=self.route_interface, vrf="Default")
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=self.traffic_dst3)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet1))
        self.abortTraffic(only_source=True)
        self.addIntersegment_DNAT(src_segment="red", dst_segment="Default", dst_ip=self.dnat_dest_ip3)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="red", dst_segment="Default", action="allow")
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=self.traffic_dst3)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet2))
        self.deleteIntersegment_DNAT(segment="red")