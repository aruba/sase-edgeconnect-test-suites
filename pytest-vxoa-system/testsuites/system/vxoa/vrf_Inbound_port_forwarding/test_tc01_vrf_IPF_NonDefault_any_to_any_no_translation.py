import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_IPF,
    pytest.mark.test_tc01_vrf_IPF_NonDefault_any_to_any_no_translation
]
class TestVrfIPFAnyAny(SystemVrfIPF, TestCase):
    """
    VXOA-56806: Testcase for IPF from default to red vrf with any to any rule without translation
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interfaces
        self.vrfs = ["red", "Default"]
        self.zones = ["Default", "Default"]
        self.fwmodes = ['AllowAll', 'StatefulSNAT']
        self.src_segment = "Default"
        self.dst_segment = "red"


    def test_tc01_vrf_IPF_NonDefault_any_to_any_no_translation(self):
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Priority in Map',
             'value': 'PortForward Passthru'
             }
            ]
        self.add_ipf_rule(src_subnet=self.ipf_src[0], dst_subnet=self.ipf_dst[0], dst_port="", vrf=self.dst_segment)
        self.sendallTraffic(src= self.traffic_src1, src_type='wanem', dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[], wanem_ip=self.flow_src_ip1, ping_int='eth1')
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
