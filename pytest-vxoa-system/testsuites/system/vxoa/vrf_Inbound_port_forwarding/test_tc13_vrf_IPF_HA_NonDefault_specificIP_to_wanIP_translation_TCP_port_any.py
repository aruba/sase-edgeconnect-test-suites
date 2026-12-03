import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_IPF,
    pytest.mark.test_tc13_vrf_IPF_HA_NonDefault_specificIP_to_wanIP_translation_TCP_port_any
]
class TestVrfIPFIpWanTCP(SystemVrfIPF, TestCase):
    """
    VXOA-56818: Testcase for IPF with HA setup from default to red vrf with specific IP to wan IP rule with translation for TCP port any.
    author: srath
    """

    def init(self):
        self.interfaces = self.apply_vrf_interfaces
        self.vrfs = ["red", "Default"]
        self.zones = ["Default", "Default"]
        self.fwmodes = ['AllowAll', 'StatefulSNAT']
        self.src_segment = "Default"
        self.dst_segment = "red"

    def test_tc13_vrf_IPF_HA_NonDefault_specificIP_to_wanIP_translation_TCP_port_any(self):
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        ipf_dst_ip = self.ipf_dst[1].split("/")[0]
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
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.flow_dst_ip1
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT IP',
             'value': ipf_dst_ip
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original IP',
             'value': self.ipf_target_ip
             }
            ]
        try:
            self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], haint1="lan1",
                               haint2="lan1", hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100)
            self.add_ipf_rule(src_subnet=self.ipf_src[1], dst_subnet=self.ipf_dst[1], dst_port="0-65535", protocol="tcp", target_ip=self.ipf_target_ip, target_port="0-65535", vrf=self.dst_segment)
            self.sendallTraffic(src=self.traffic_src1, src_type='wanem', dst=self.traffic_dst1, dst_type='tg', translated_dst_ip=ipf_dst_ip, ping=False, tcp_ports=[self.ipf_port[0]], udp_ports=[], wanem_ip=self.flow_src_ip1, ping_int='eth1')
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=self.ipf_port[0], multiple_details=True, expected_flow_details=expected_flow_details))
        finally:
            self.deleteHAgroup()