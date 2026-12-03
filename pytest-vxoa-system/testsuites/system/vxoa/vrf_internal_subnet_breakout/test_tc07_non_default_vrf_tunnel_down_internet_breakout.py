import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_internal_subnet_breakout,
    pytest.mark.test_tc07_non_default_vrf_tunnel_down_internet_breakout
]
class TestNonDefaultvrfTunnelDownInternetBreakout(SystemVrfInternalSubnetBreakoutTemp, TestCase):
    """
    Testcase to check internet traffic flow when primary INET1 tunnel is down. It's a regression with Non default vrf
    author: srath
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs = ["red"]
        self.zones = ["Default"]
        self.src_segment = "red"
        self.dst_segment = "Default"

    def test_tc07_non_default_vrf_tunnel_down_internet_breakout(self):
        BIOdetail = {'name': "CatchIcmp",
                     'wanPorts': {"primary": ['2', '1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_CatchIcmp\":{\"entry\":{\"1000\":{\"application\":\"Icmp\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_detail_internet = [
            {'section': 'Internet',
             'sub_section': 'Internet',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             },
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
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.passthrough_tunnels[0]
             }
        ]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="red", dst_segment="Default", action="allow")
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.tunnel_alias[0], state="down")
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=self.traffic_dst3)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet))
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.tunnel_alias[0], state="up")