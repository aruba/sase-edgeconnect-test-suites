import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_app_detect,
    pytest.mark.test_tc13_HTTPS_request_Non_default_externalIP
]
class TestVrfHTTPSNondefaultexternal(SystemVxoaVrfAppDetectTemp, TestCase):
    """
    VXOA-57382: Testcase for HTTPS request on non default vrf to external IP
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue","red"]
        self.zones = ["Default","Default"]
        self.src_segment = "blue"
        self.dst_segment = "Default"
        self.AVC_domain = self.cache_domains[1] + " (DNS snooped)"
        if self.beyond952:
            self.AVC_domain = self.cache_domains[1]
        self.app = "Google (http-domain)"

    def test_tc13_HTTPS_request_Non_default_externalIP(self):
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
                 'value': self.app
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
            self.add_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[2])
            self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="blue", dst_segment="Default", action="allow")
            self.verify_HTTPS_Traffic(tg=self.traffic_src[0], domain=self.cache_domains[1], https=True)
            assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_domain=self.cache_domains[1], sp=self.sp1, port=443, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        finally:
            self.remove_nameserver_tg(tg=self.traffic_src[0], nameserver=self.dst_ip[2])
