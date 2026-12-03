import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_passthrough_unshaped_non_default_zone_vrf_disabled
]
class TestIpsInlinePassthroughUnshapedNonDefaultZoneVrfDisabled(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify IPS Inline for passthrough-unshaped traffic with non-default ZBF VRF disabled
    VXOA-XXXXX
    author: lab_user
    Steps:
        Disable VRF
        Configure ips inline and apply default profile
        BIO configured with mesh topology in setup case itself, check if it configured as mesh or not.
        Apply two non default zones to appliances
        Add security policy to inspect traffic between non default zones.
        Add policy to choose traffic via tunnels passthrough shaped.
        Run traffic between tgs
        Verify flows
        Clear configuration
    """

    def init(self):
        self.new_zones = ["Zone3", "Zone4"]
        self.app1_interfaces = [self.sp1_intf_to_tg, "wan0"] #sp1 and sp2 interface
        self.app2_interfaces = [self.sp2_intf_to_tg, "wan0"] #sp1 and sp2 interface

    def test_ips_inline_passthrough_unshaped_non_default_zone_vrf_disabled(self):
        self.disable_vrf()
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile="Default")
        self.add_zones(zones=self.new_zones)
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.app1_interfaces, zones=self.new_zones)
        self.update_deployment_profile(sp=self.sp2, all_update=False, zone_update=True, interfaces=self.app2_interfaces, zones=self.new_zones)
        self.configurePassthroughUnshaped()
        self.addSecurityPolicy_GMS(self.sp1, src_zone=self.new_zones[0], dst_zone=self.new_zones[1], action="inspect")
        self.addSecurityPolicy_GMS(self.sp2, src_zone=self.new_zones[1], dst_zone=self.new_zones[0], action="inspect")
        src_zone_id = self.get_zone_id_vrf(zone_name=self.new_zones[0])
        dst_zone_id = self.get_zone_id_vrf(zone_name=self.new_zones[1])
        src_zone = self.new_zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.new_zones[1] + " (" + str(dst_zone_id) + ")"
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Map Name',
             'value': "map1"
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Priority in Map',
             'value': "10"
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Configured Tx Action',
             'value': "pass-through-unshaped"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Allow"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }
            ]
        self.flow_index = -1   # Always interested in the last flow
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, section='General',sub_section='Stats', flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, section='General',sub_section='Stats', flow_field="Inbound Ratio", value=''))
        expected_flow_details[5]["value"] = dst_zone
        expected_flow_details[6]['value'] = src_zone
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp2, multiple_details=True, expected_flow_details=expected_flow_details))

    def clear_config(self):
        self.deleteroutemap()
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.app1_interfaces,
                                      zones=["Default", "Default"])
        self.update_deployment_profile(sp=self.sp2, all_update=False, zone_update=True, interfaces=self.app2_interfaces,
                                      zones=["Default", "Default"])
        self.enable_vrf()
        self.delete_zones(self.new_zones)


