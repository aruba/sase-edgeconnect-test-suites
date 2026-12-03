import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc06_dns_proxy_multiple_Nondefault_vrf
]
class TestVrfMultipleNonDfeaultDnsProxy(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57034: Testcase for dns proxy with multiple non-default vrfs
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue", "red"]
        self.zones = ["Default","Default"]
        self.src_segment1 = "blue"
        self.dst_segment1 = "blue"
        self.expected_loopback1 = "SELF " + self.loopbackint1
        self.src_segment2 = "red"
        self.dst_segment2 = "red"
        self.expected_loopback2 = "SELF " + self.loopbackint2

    def test_tc06_dns_proxy_multiple_Nondefault_vrf(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        src_seg_id1 = self.get_segment_id(segment=self.src_segment1)
        dst_seg_id1 = self.get_segment_id(segment=self.dst_segment1)
        src_seg_id2 = self.get_segment_id(segment=self.src_segment2)
        dst_seg_id2 = self.get_segment_id(segment=self.dst_segment2)
        src_seg1 = self.src_segment1 + " (" + str(src_seg_id1) + ")"
        dst_seg1 = self.dst_segment1 + " (" + str(dst_seg_id1) + ")"
        src_seg2 = self.src_segment2 + " (" + str(src_seg_id2) + ")"
        dst_seg2 = self.dst_segment2 + " (" + str(dst_seg_id2) + ")"
        expected_flow_details1 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg1
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg1
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'DNS Proxy Processed',
             'value': 'Yes'
             }]
        expected_flow_details2 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': self.expected_loopback1
             }]
        expected_flow_details3 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg2
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg2
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'DNS Proxy Processed',
             'value': 'Yes'
             }]
        expected_flow_details4 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': self.expected_loopback2
             }]
        self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1], loopback=self.loopbackint1, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr1, serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain1, append=True)
        self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[2], loopback=self.loopbackint2, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr2, serverB_addr=self.dnsserversB_addr2, serverA_domains=self.dnsserversA_domain2, append=True)
        self.verify_dns_traffic(tg=self.traffic_src[0], domain=self.localdns[0], expected_ip=self.dst_ip[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[3], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details1))
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[3], dst_ip=self.dst_ip[0], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details2))
        self.verify_dns_traffic(tg=self.traffic_src[1], domain=self.localdns[1], expected_ip=self.dst_ip[1])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[4], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details3))
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[4], dst_ip=self.dst_ip[1], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details4))
        self.deletednsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1])
        self.deletednsproxy(sp=self.sps[0], vrf=self.dnsservervrf[2])