import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc10_dns_proxy_vrf_with_ZBF_on_other_vrf_ZBF_off
]
class TestVrfZbfDnsProxy(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57038: Testcase for dns proxy with ZBF on for required vrf and off for other vrf
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue", "blue"]
        self.zones_sp1 = ["Default","Default"]
        self.zones_sp2 = [self.dns_proxy_zones[1], self.dns_proxy_zones[1]]
        self.src_segment = "blue"
        self.dst_segment = "blue"
        self.expected_loopback = "SELF " + self.loopbackint1

    def test_tc10_dns_proxy_vrf_with_ZBF_on_other_vrf_ZBF_off(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones_sp1)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones_sp2)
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
        self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1], loopback=self.loopbackint1, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr1, serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain1)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.dns_proxy_zones[1], src_segment="blue", dst_segment="blue", action="allow", rule='enable')
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.dns_proxy_zones[1], src_segment="red", dst_segment="red", action="allow", rule='disable')
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.dns_proxy_zones[1], src_segment="Default", dst_segment="Default", action="allow", rule='disable')
        self.verify_dns_traffic(tg=self.traffic_src[0], domain=self.localdns[0], expected_ip=self.dst_ip[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[3], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details1))
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[3], dst_ip=self.dst_ip[0], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details2))
        self.deletednsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1])