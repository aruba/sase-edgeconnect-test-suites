import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_internal_subnet_breakout,
    pytest.mark.test_tc02_default_to_non_default_vrf_internal_subnet
]
class TestVrfDefaultToNondefaultVrfInternalSubnet(SystemVrfInternalSubnetBreakoutTemp, TestCase):
    """
    Testcase to check if traffic from default vrf is not affected by non-default vrf internal subnet.
    author: srath
    """
    def test_tc02_default_to_non_default_vrf_internal_subnet(self):
        expected_flow_detail_internet = [
            {'section': 'Internet',
             'sub_section': 'Internet',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': self.breakout_interface
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             }]
        expected_flow_detail_internal_subnet = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': "Bonded Tunnel"
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             }]
        self.add_internal_subnet(vrfs=['red'], subnets=self.internal_subnets)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_detail_internal_subnet))
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=self.traffic_dst2)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet))
        self.keep_default_internal_subnet()