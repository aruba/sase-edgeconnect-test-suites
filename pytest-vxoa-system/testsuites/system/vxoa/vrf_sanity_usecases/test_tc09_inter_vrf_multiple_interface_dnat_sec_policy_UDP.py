import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.test_tc09_inter_vrf_multiple_interface_dnat_sec_policy_UDP
]
class TestVrfInterVrfMultipleInterfaceDnatSecPolicyUDP(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Testcase for inter vrf with multiple interfaces having different vrfs with Inter segment DNAT rule and security policy for UDP traffic.
    author: srath
    """

    def init(self):
        self.interfaces = [self.apply_vrf_interface1, self.apply_vrf_interface2]
        self.vrfs_sp1 = ["red", "blue"]
        self.vrfs_sp2 = ["red", "blue"]
        self.zones = ["Default", "Default"]
        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp2[1]
        self.udp_ports = [self.ports[0]]

    def test_tc09_inter_vrf_multiple_interface_dnat_sec_policy_UDP(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp2, zones=self.zones)
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[1], dst_ip=self.dnat_dest_ip2)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrfs_sp1[0],dst_segment=self.vrfs_sp2[1], action="allow")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst2, ping=False, tcp_ports=[], udp_ports=self.udp_ports)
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
             'value': self.snat_ip[1]
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[1]
             }]
        time.sleep(60)
        #kill command to replicate ctrl+c then only udp flow is displaying in flows with both inound and outbound bytes, without kill its in one directon only
        [sess.execute("killall -SIGINT iperf") for sess in [self.traffic_dst_sess, self.traffic_src_sess]]
        time.sleep(5)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=self.udp_ports[0], multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=self.udp_ports[0], multiple_details=True, expected_flow_details=expected_flow_details_sp2))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=self.udp_ports[0],section='General', sub_section='Stats', flow_field="Outbound Ratio",value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=self.udp_ports[0],section='General', sub_section='Stats', flow_field="Inbound Ratio",value=''))

    def clear_script(self):
        try:
            self.deleteIntersegment_DNAT(self.vrfs_sp1[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)