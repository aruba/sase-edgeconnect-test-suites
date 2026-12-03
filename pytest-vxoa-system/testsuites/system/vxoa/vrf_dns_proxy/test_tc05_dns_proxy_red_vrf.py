import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc05_dns_proxy_red_vrf
]
class TestVrfRedDnsProxy(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57033: Testcase for dns proxy with red vrf
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["red", "red"]
        self.zones = ["Default","Default"]
        self.src_segment = "red"
        self.dst_segment = "red"
        self.expected_loopback = "SELF " + self.loopbackint2

    def test_tc05_dns_proxy_red_vrf(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_details1 = [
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
             'sub_section': 'Stats',
             'flow_field': 'DNS Proxy Processed',
             'value': 'Yes'
             }]
        expected_flow_details2 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': self.expected_loopback
             }]
        self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[2], loopback=self.loopbackint2, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr2, serverB_addr=self.dnsserversB_addr2, serverA_domains=self.dnsserversA_domain2)
        time.sleep(20)
        self.verify_dns_traffic(tg=self.traffic_src[1], domain=self.localdns[1], expected_ip=self.dst_ip[1])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[4], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details1))
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[4], dst_ip=self.dst_ip[1], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details2))
        self.deletednsproxy(sp=self.sps[0], vrf=self.dnsservervrf[2])
