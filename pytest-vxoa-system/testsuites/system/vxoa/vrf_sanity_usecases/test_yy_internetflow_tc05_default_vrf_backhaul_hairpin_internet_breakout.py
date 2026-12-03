import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.systemtest_vrf_sanity_internet_flow,
    pytest.mark.test_tc05_vrf_sanity_default_vrf_backhaul_hairpin_internet_breakout
]
class TestVrfDefaultVrfBackhaulHairpinInternetBreakout(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Testcase to check if internet traffic is backhauling from default vrf.
    author: srath
    Modified: Daneswari -Added strict flow verification.
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs = ["Default"]
        self.zones = ["Default"]
        self.src_segment = "Default"
        self.dst_segment = "Default"

    def test_tc05_vrf_sanity_default_vrf_backhaul_hairpin_internet_breakout(self):
        BIOdetail = {'name': "CatchIcmp",
                     'wanPorts': {"primary": ['1', '2'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_CatchIcmp\":{\"entry\":{\"1000\":{\"application\":\"Icmp\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO="CatchIcmp", sps=[self.sp1, self.sp2])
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
             }]

        expected_flow_detail_Hairpin1 = [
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
             'flow_field': 'LAN routing',
             'value': 'HAIRPIN1'
             }
        ]

        expected_flow_detail_Hairpin2 = [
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
             'flow_field': 'LAN routing',
             'value': 'HAIRPIN2'
             }
            ]
        internetip=(lab_credentials.get('ip_0385'))
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.add_route_vrf(sps=[self.sp2], prefix=self.route_prefix, nexthop=self.route_nexthop, interface=self.route_interface, vrf="Default")
        time.sleep(90)
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=internetip)
        time.sleep(10)
        self.validate_ping_traffic()
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=internetip, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet))
        self.flow_count = 2
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=internetip, sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_Hairpin1))
        self.flow_index = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=internetip, sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_Hairpin2))
        self.flow_count = 1
        self.flow_index = 0