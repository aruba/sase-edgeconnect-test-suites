import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_internet_backhaul_via_overlay_non_default_to_default_zbf_vrf_disabled
]
class TestIpsInlineInternetBackhaulViaOverlayNonDefaultToDefaultZbfVrfDisabled(SystemVxoaIDSIPSTemp, TestCase):
    """
    VRF disabled, configure ips inline and verify the backhaul internet traffic between non default to default zbf
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Disable VRF
      2. Create route 0.0.0.0/0 on SP2
      3. Set IDS/IPS mode to "IPS Inline"
      4. Apply Default signature profile to appliances
      5. Add security policy to inspect traffic for src_zone=<non_default_zone>, dst_zone="Default" on SP1
      6. Add security policy to inspect traffic for src_zone=<non_default_zone>, dst_zone="Default" on SP2
      7. Send traffic to internet
      8. Verify flow details - verify flow fields "IPS Mode", "WAN Routing", and "Internet flow"
    """

    def init(self):
        pass

    def test_ips_inline_internet_backhaul_via_overlay_non_default_to_default_zbf_vrf_disabled(self):
        self.disable_vrf()
        #self.spsessions[1].execute("subnet 0.0.0.0/0 nexthop 0.0.0.0 interface default metric 50")
        self.create_static_route(self.sp2, subnet="0.0.0.0/0", nhop="0.0.0.0", metric=50, zone_id=0)
        time.sleep(30)
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile="Default")
        self.add_zones(zones=[self.ids_zone[0]])
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=[self.ids_zone[1]], zones=[self.ids_zone[0]])
        self.addSecurityPolicy_GMS(self.sp1, src_zone=self.ids_zone[0], dst_zone="Default", action="inspect")
        self.addSecurityPolicy_GMS(self.sp2, src_zone=self.ids_zone[0], dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': 'Strict'
            },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'to_%s_%s' % (self.sp2['name'], self.BIO)
            },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Internet flow',
             'value': 'Yes'
            }
        ]
        self.spsessions[0].execute("show subnet")
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        self.flow_index = -1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()

    def clear_config(self):
        self.delete_static_routes(self.sp2)
        self.enable_vrf()
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=[self.ids_zone[1]], zones=["Default"])
