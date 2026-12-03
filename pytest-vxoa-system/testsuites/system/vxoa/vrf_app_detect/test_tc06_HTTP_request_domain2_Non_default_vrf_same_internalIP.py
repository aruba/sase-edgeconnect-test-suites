import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_app_detect,
    pytest.mark.test_tc06_HTTP_request_domain2_Non_default_vrf_same_internalIP
]
class TestVrfHTTPNondefaultdomain2(SystemVxoaVrfAppDetectTemp, TestCase):
    """
    VXOA-57375: Testcase for HTTP requests from non default vrf to domain 2 with same internal IP
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]
        self.src_segment = "red"
        self.dst_segment = "red"
        self.AVC_domain = self.cache_domains[2] + " (DNS snooped)"
        if self.beyond952:
            self.AVC_domain = self.cache_domains[2]
        #self.app = "Http (port-protocol)"
        #self.app = "Http "+ self.app_name_ending
        self.app = ["Http (port-protocol)","Http (dpi)"]
    def test_tc06_HTTP_request_domain2_Non_default_vrf_same_internalIP(self):
        try:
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
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': self.app[0]
                 },
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.AVC_domain
                 }
            ]
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
            # Steps to verify HTTP traffic
            self.flush_dns_Cache(sp=self.sp1)
            self.add_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[0])
            self.verify_HTTPS_Traffic(tg=self.traffic_src[1], domain=self.cache_domains[2], https=False)
            #assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[0], sp=self.sp1, port=80, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
            res = self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[0], sp=self.sp1, port=80, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m')
            if not res:
                expected_flow_details[2]['value'] = self.app[1]
                assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[0], sp=self.sp1, port=80, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        finally:
            self.remove_nameserver_tg(tg=self.traffic_src[1], nameserver=self.dst_ip[0])
            self.resetFlows()
