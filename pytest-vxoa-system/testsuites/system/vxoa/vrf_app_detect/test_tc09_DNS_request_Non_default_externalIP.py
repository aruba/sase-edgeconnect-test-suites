import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_app_detect,
    pytest.mark.test_tc09_DNS_request_Non_default_externalIP
]
class TestVrfDNSNondefaultexternal(SystemVxoaVrfAppDetectTemp, TestCase):
    """
    VXOA-57378: Testcase for DNS request on non default vrf to external IP
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue", "red"]
        self.zones = ["Default","Default"]
        self.src_segment = "blue"
        self.dst_segment = "Default"
        self.AVC_domain = self.cache_domains[3] + " (DNS snooped)"
        if self.beyond952:
            self.AVC_domain = self.cache_domains[3]
        #self.app = "Dns (port-protocol)"
        #self.app = self.cache_domains[3] + " (domain)"
        #self.app1 = "Dns "+ self.app_name_ending
        self.app1 = ["Dns (port-protocol)", "Dns (dpi)"]
        self.app2 = "Google (domain)"

    def test_tc09_DNS_request_Non_default_externalIP(self):
        try:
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
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': self.app1[0]
                 },
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': 'unknown'
                 }
            ]

            expected_flow_details2 = [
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
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': self.app2
                 },
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.AVC_domain
                 }
            ]
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="blue", dst_segment="Default", action="allow")
            self.flush_dns_Cache(sp=self.sp1)
            time.sleep(20)
            self.verify_dns_traffic(tg=self.traffic_src[0], domain=self.cache_domains[3], name_server=self.dst_ip[2])
            #assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[2], sp=self.sp1, port=53,multiple_details=True, expected_flow_details=expected_flow_details1))
            res = self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[2], sp=self.sp1, port=53,multiple_details=True, expected_flow_details=expected_flow_details1)
            if not res:
                expected_flow_details1[2]['value'] = self.app1[1]
                assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[2], sp=self.sp1, port=53,multiple_details=True, expected_flow_details=expected_flow_details1))
            self.verify_dns_traffic(tg=self.traffic_src[0], domain=self.cache_domains[3], name_server=self.dst_ip[2])
            self.flow_index = 1
            assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[2], sp=self.sp1, port=53, multiple_details=True, expected_flow_details=expected_flow_details2))
        finally:
            self.flow_index = 0
