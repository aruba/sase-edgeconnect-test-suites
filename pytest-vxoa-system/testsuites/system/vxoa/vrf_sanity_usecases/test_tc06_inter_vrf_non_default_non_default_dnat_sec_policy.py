import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.test_tc06_inter_vrf_non_default_non_default_dnat_sec_policy
]
class TestVrfInterVrfNonDefaultNonDefaultDnatSecPolicy(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Testcase for inter vrf with Non-default segment one side and Non-default segment other side with Inter segment DNAT rule and Security policy.
    author: srath
    """

    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs_sp1 = ["blue"]
        self.vrfs_sp2 = ["red"]
        self.zones = ["Default"]
        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp2[0]

    def test_tc06_inter_vrf_non_default_non_default_dnat_sec_policy(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp2, zones=self.zones)
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[0], dst_ip=self.dnat_dest_ip1)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrfs_sp1[0],dst_segment=self.vrfs_sp2[0], action="allow")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(10)
        self.validate_ping_traffic()
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_details_sp1 = [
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
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': self.dnat_rule_id[0]
             }]

        expected_flow_details_sp2 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[0]
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[0]
             }]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details_sp2))
        # Inbound and outbound fields should not be empty so, assert_false(value as empty)
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, section='General', sub_section='Stats',flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, section='General', sub_section='Stats',flow_field="Inbound Ratio", value=''))

    def clear_script(self):
        try:
            self.deleteIntersegment_DNAT(self.vrfs_sp1[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)