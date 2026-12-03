import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_internal_subnet_breakout,
    pytest.mark.test_tc10_non_default_vrf_backhaul_hairpin_internet_breakout_CFDTE823_route_zone_None
]
class Test10VrfNonDefaultVrfBackhaulHairpinInternetBreakoutCFDTE823(SystemVrfInternalSubnetBreakoutTemp, TestCase):
    """
    Jira ID: VXOA-61447
    Testcase to check if internet traffic is backhauling from Non default vrf.
    TE-823: Internet traffic, Backhaul Via Overlay, interaction with zone associated(None) to default route (VXOA-59388)
    author: Daneswari
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs = ["red"]
        self.zones = ["Default"]
        self.src_segment = "red"
        self.dst_segment = "Default"
        self.test_overlay = "CatchIcmp"

    def test_tc10_non_default_vrf_backhaul_hairpin_internet_breakout_CFDTE823_route_zone_None(self):
        BIOdetail = {'name': self.test_overlay,
                     'wanPorts': {"primary": ['1', '2'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_"+self.test_overlay+"\":{\"entry\":{\"1000\":{\"application\":\"Icmp\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        vrf_seg_id = self.get_segment_id(segment=self.src_segment)
        default_seg_id = self.get_segment_id(segment=self.dst_segment)
        vrf_seg = self.src_segment + " (" + str(vrf_seg_id) + ")"
        default_seg = self.dst_segment + " (" + str(default_seg_id) + ")"
        #To get zone id for unknwon zone. can only request from appliance.
        vrf_zone_map = applianceGetBySp(tail_url="vrfZonesMap", sp=self.sp1)
        vrfs_zones = vrf_zone_map[str(vrf_seg_id)]
        for zones in list(vrfs_zones.values()):
            if zones['name'] == "Unknown":
                unknown_zone_id = zones['id']
                break
        default_zone_id = self.get_zone_id_vrf('Default', 'Default')
        default_zone = 'Default' + " (" + str(default_zone_id) + ")"
        unknown_zone = 'Unknown' + " (" + str(unknown_zone_id) + ")"
        expected_flow_detail_internet = [
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'to_autovrf-ecvc_'+self.test_overlay},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'to_autovrf-ecvc_'+self.test_overlay},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action', 'value': 'to_autovrf-ecvc_'+self.test_overlay},
            #{'section': 'General', 'sub_section': 'Route', 'flow_field': 'Subnet', 'value': '0.0.0.0/0 (50) (Non-Local)'},
            #{'section': 'General', 'sub_section': 'Route', 'flow_field': 'Subnet', 'value': '0.0.0.0/0 (50) (Non-Local) rnid 1966200'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Subnet', 'value': '0.0.0.0/0 (50) (Non-Local) rnid 1972260'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': vrf_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': vrf_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Allowed by peer'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': unknown_zone}]
        expected_flow_detail_Hairpin1 = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': vrf_seg },
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': default_seg },
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action','value': 'to_autovrf-ecva_' + self.test_overlay},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'to_autovrf-ecva_' + self.test_overlay},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action', 'value': 'to_autovrf-ecva_' + self.test_overlay},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN1' },
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Checked by hairpin flow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': default_zone}]
        expected_flow_detail_Hairpin2 = [
            {'section': 'Internet', 'sub_section': 'Internet', 'flow_field': 'Internet flow', 'value': 'Yes' },
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'Passthrough_INET1_' + self.test_overlay},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'Passthrough_INET1_' + self.test_overlay},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': vrf_seg },
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': default_seg },
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN2' },
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': default_zone}
        ]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.add_route_vrf(sps=[self.sp2], prefix=self.route_prefix, vrf="red")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="red", dst_segment="Default", action="allow")
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=self.traffic_dst3)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet))
        self.flow_count = 2
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_Hairpin1))
        self.flow_index = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_Hairpin2))
        self.flow_count = 1
        self.flow_index = 0