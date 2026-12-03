import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_ids_non_default_zone_vrf_disabled
]
class TestIdsNonDefaultZoneVrfDisabled(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify ids on non default zone with vrf disabled
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Disable segmentation
      2. Set IDS/IPS mode to "IDS"
      3. Apply Default signature profile to appliances
      4. Create non-default zone
      5. Associate relevant interface (connected to src tg) on SP1 with that zone
      6. Add security policy on SP1 with src_zone=<non_default_zone>, dst_zone=Default and action="inspect"
      7. Send internet traffic and verify flow details
      8. Send sdwan traffic to remote tg through peer appliance and verify flow details
    """

    def init(self):
        pass

    def test_ids_non_default_zone_vrf_disabled(self):
        self.disable_vrf()
        self.apply_ids_ips(mode='ids')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ids')
        self.verify_appliance_signature_profile(profile="Default")
        self.add_zones(zones=[self.ids_zone[0]])
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=[self.ids_zone[1]], zones=[self.ids_zone[0]])
        self.addSecurityPolicy_GMS(self.sp1, src_zone=self.ids_zone[0], dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Enabled"
             }
            ]
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        self.flow_index = -1
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))

    def clear_config(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=[self.ids_zone[1]],
                                      zones=["Default"])
        self.enable_vrf()
        
