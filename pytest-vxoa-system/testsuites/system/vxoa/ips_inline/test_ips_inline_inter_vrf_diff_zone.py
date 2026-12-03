import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_inter_vrf_non_default_zone
]
class TestIpsInlineInterVrfNonDefaultZoneVrf(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify IPS Inline with inter vrf segments and non-default zone.
    VXOA-XXXXX
    author: lab_user
    Steps:
        Configure ips inline and apply default profile
        Add two segments and apply to appliances
        Apply two different zones to appliances
        Add inter segment Dnat rule and add security policy to inspect traffic between different zones.
        Run traffic between tgs
        Verify flows
        Clear configuration
    """

    def init(self):
        self.new_zones = ["Zone5", "Zone6"]
        #self.interfaces = ["lan2", "lan1"] #sp1 and sp2 interface
        self.interfaces = [self.sp1_intf_to_tg, self.sp2_intf_to_tg]  # sp1 and sp2 interface
        self.vrfs = self.drive_data['all_segments']

    def test_ips_inline_inter_vrf_non_default_zone(self):
        #self.enable_vrf() #Configured in setup
        self.add_segments(self.vrfs)
        self.enableSubnetSharing_vrf(self.sps)
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile="Default")
        self.add_zones(zones=self.new_zones)
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[0]],vrfs=[self.vrfs[0]], zones=[self.new_zones[0]])
        self.update_deployment_profile_vrf(sp=self.sp2, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[1]],vrfs=[self.vrfs[1]], zones=[self.new_zones[1]])
        dnat_dest_ip = ".".join(self.flow_dst_ip1.split(".")[:-1])+".0/24"
        self.addIntersegment_DNAT(src_segment=self.vrfs[0], dst_segment=self.vrfs[1], dst_ip=dnat_dest_ip)
        self.addSecurityPolicy_vrf(src_zone=self.new_zones[0], dst_zone=self.new_zones[1], src_segment=self.vrfs[0], dst_segment=self.vrfs[1],action="inspect")
        src_seg_id = self.get_segment_id(segment=self.vrfs[0])
        dst_seg_id = self.get_segment_id(segment=self.vrfs[1])
        src_seg = self.vrfs[0] + " (" + str(src_seg_id) + ")"
        dst_seg = self.vrfs[1] + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.vrfs[0], zone_name=self.new_zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.vrfs[1], zone_name=self.new_zones[1])
        src_zone = self.new_zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.new_zones[1] + " (" + str(dst_zone_id) + ")"
        expected_flow_details = [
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
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, section='General',sub_section='Stats', flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, section='General',sub_section='Stats', flow_field="Inbound Ratio", value=''))

    def clear_config(self):
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[0]],vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(sp=self.sp2, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[1]],vrfs=["Default"], zones=["Default"])
        self.delete_segments()
        self.delete_zones(self.new_zones)
