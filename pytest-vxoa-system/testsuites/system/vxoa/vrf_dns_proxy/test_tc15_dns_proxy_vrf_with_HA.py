import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc15_dns_proxy_vrf_with_HA
]
class TestVrfHADnsProxy(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-57043: Testcase for dns proxy with vrf and HA
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue", "blue"]
        self.zones = ["Default","Default"]
        self.src_segment = "blue"
        self.dst_segment = "blue"
        self.expected_loopback = "SELF " + self.loopbackint1

    def test_tc15_dns_proxy_vrf_with_HA(self):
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
        try:
            self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], haint1="lan1", haint2="lan1")
            time.sleep(60)
            self.setdnsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1], loopback=self.loopbackint1, serverA_caching='off', serverB_caching='off', serverA_addr=self.dnsserversA_addr1, serverB_addr=self.dnsserversB_addr1, serverA_domains=self.dnsserversA_domain1)
            time.sleep(30)
            self.verify_dns_traffic(tg=self.traffic_src[0], domain=self.localdns[0], expected_ip=self.dst_ip[0])
            assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[3], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details1))
            assert_true(self.verifyFlowDetail(src_ip=self.src_ip[3], dst_ip=self.dst_ip[0], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details2))
        finally:
            self.deletednsproxy(sp=self.sps[0], vrf=self.dnsservervrf[1])
            self.deleteHAgroup()
