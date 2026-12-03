import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.systemtest_vrf_sanity_internet_flow,
    pytest.mark.test_tc01_vrf_sanity_default_vrf_internal_subnet_breakout
]
class TestVrfDefaultVrfInternalSubnetBreakout(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Testcase to check default vrf internal subnet and breakout.
    author: srath
    Modified: Daneswari -Added strict flow verification.
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs = ["Default"]
        self.zones = ["Default"]
        self.src_segment = "Default"
        self.dst_segment = "Default"

    def test_tc01_vrf_sanity_default_vrf_internal_subnet_breakout(self):
        BIOdetail = {'name': "CatchIcmp",
                     'wanPorts': {"primary": ['1', '2'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_CatchIcmp\":{\"entry\":{\"1000\":{\"application\":\"Icmp\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO="CatchIcmp", sps=[self.sp1, self.sp2])
        time.sleep(60)
        expected_flow_detail_internet = [
            {'section': 'Internet',
             'sub_section': 'Internet',
             'flow_field': 'Internet flow',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': "wan1"
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             }]
        expected_flow_detail_internal_subnet = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': "Bonded Tunnel"
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             }]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True)
        self.validate_ping_traffic()
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_detail_internal_subnet))
        internetip = (lab_credentials.get('ip_0385'))
        self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=internetip)
        time.sleep(10)
        self.validate_ping_traffic()
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=internetip, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_detail_internet))



