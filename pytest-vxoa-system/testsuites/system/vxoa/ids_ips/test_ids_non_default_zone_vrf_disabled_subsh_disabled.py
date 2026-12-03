import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_ids_non_default_zone_vrf_disabled_subsh_disabled
]
class TestIdsNonDefaultZoneVrfDisabledSubshDisabled(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify ids on non default zone with vrf disabled and subsh disabled
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Disable segmentation/VRF
      2. Disable subnet sharing
      3. Set IDS/IPS mode to "IDS"
      4. Apply default signature profile to appliances
      5. Create non-default zone
      6. Associate relevant interface (connected to src tg) on SP1 with that zone
      7. Add security policy on SP1 with src_zone=<non_default_zone>, dst_zone=Default and action="inspect"
      8. Send sdwan traffic to remote tg through peer appliance and verify flow details
    """

    def init(self):
        pass

    def test_ids_non_default_zone_vrf_disabled_subsh_disabled(self):
        self.disable_vrf()
        self.enableSubnetSharing(add_local_lan=False, add_local_wan=False)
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
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))

    def clear_config(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=[self.ids_zone[1]],
                                      zones=["Default"])
        self.enableSubnetSharing(add_local_lan=True, add_local_wan=True)
        self.enable_vrf()
        
