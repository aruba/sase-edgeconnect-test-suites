import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_inter_vrf_diff_zone_match_rule,
    pytest.mark.systemtest_ids_ips_inline_mini_reg
]
class TestIpsInlineInterVrfNondefaultZoneVrfMatchRule(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify IPS inline diff non-default and diff segments run tg to tg trfc to match idsips rule
    VXOA-XXXXX
    Category/group:Security
    Feature:IDS/IPS
    Steps:
    Configure ips inline and apply default profile
    Add two segments and apply to appiances
    Apply two different zones to appliiances
    Add inter segment Dnat rule and add security policy to inspect traffic between different zones.
    Run traffic between tgs to match idsips rule
    Verify flows and alerts
    Clear configuration
    author: ddaneswari
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        self.new_zones = ["Zone10", "Zone11"]
        #self.interfaces = ["lan2", "lan1"] #sp1 and sp2 interface
        self.interfaces = [self.sp1_intf_to_tg, self.sp2_intf_to_tg]  # sp1 and sp2 interface
        self.vrfs = self.drive_data['all_segments']
        self.profile_name = "Default"

    def test_ips_inline_inter_vrf_diff_zone_match_rule(self):
        self.flow_index = -1  # Always interested in the last flow
        self.add_segments(self.vrfs)
        self.enableSubnetSharing_vrf(self.sps)
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile=self.profile_name)
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile=self.profile_name)
        self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],self.profile_name)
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
             'value': "Deny - IPS Drop"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Drop Reason',
             'value': self.rule_id+":"+self.pattern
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
        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])
        #send tfc
        self.step.genStep("Send traffic, iperf server with http port and curl client")
        logging.info(f"iperf -s -p {self.port} &")
        self.dst_sess1.execute(f"iperf -s -p {self.port} &")
        time.sleep(5)
        logging.info(f"curl -v -A {self.content}  {self.flow_dst_ip1} &")
        self.src_sess1.execute(f"curl -v -A {self.content}  {self.flow_dst_ip1} &")
        time.sleep(30)
        self.spsessions[0].execute('active-flows reset-all')
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        ecos_info = {
                "mode": "ips-inline",
                "src-vrf": self.vrfs[0],
                "dst-vrf": self.vrfs[1],
                "src-zone": self.new_zones[0],
                "dst-zone": self.new_zones[1]
        }

        self.verify_ecos_info(self.sp1['name'], ecos_info)
        #verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
        assert_true(int(no_of_matches_after_tfc) > int(
            no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
        no_of_matches_after_tfc, no_of_matches))
        assert_true(int(no_of_events_after_trfc) > int(
            no_of_events), "Events found after scan %s and events found before %s" % (
            no_of_events_after_trfc, no_of_events))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', section='General',sub_section='Stats', flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', section='General',sub_section='Stats', flow_field="Inbound Ratio", value=''))

    def clear_config(self):
        self.dst_sess1.execute("killall -9 iperf")
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[0]],vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(sp=self.sp2, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[1]],vrfs=["Default"], zones=["Default"])
        self.delete_segments()
        self.delete_zones(self.new_zones)