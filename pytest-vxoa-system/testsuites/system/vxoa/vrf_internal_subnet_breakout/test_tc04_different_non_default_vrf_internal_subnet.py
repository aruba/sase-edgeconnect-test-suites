import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_internal_subnet_breakout,
    pytest.mark.test_tc04_different_non_default_vrf_internal_subnet
]
class TestVrfDiffNonDefaultVrfInternalSubnet(SystemVrfInternalSubnetBreakoutTemp, TestCase):
    """
    Testcase to check if traffic from a non default vrf is not affected by internal subnet configured for another non default vrf.
    author: srath
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs = ["blue"]
        self.zones = ["Default"]
        self.src_segment = "blue"
        self.dst_segment = "Default"

    def test_tc04_different_non_default_vrf_internal_subnet(self):
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_detail_internet = [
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
             'value': dst_seg
             }]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.add_internal_subnet(vrfs=['red'], subnets=[(lab_credentials.get('ip_3113') + '/32')])
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=self.traffic_dst2)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet))
        self.keep_default_internal_subnet()